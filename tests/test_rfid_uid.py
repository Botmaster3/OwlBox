"""Vollständige UIDs: 4-Byte-Chips (MIFARE Classic) wie bisher, 7-Byte-Chips
(NTAG213/215) über Cascade Level 2 – und Umstellung alter Kurz-Kennungen."""
import time

from owlbox import repository
from owlbox.engine import Engine
from owlbox.rfid.mfrc522_reader import Mfrc522Reader


class FakeMfrc522:
    """Bildet das ISO-14443-3-Verhalten eines Chips auf Ebene der
    mfrc522-Paket-Aufrufe nach (Request, Anticoll, ToCard, CRC)."""

    MI_OK, MI_ERR = 0, 2
    PICC_REQIDL = 0x26
    PCD_TRANSCEIVE = 0x0C
    BitFramingReg = 0x0D

    def __init__(self, uid, select_ok=True, corrupt_level2=False):
        self.uid = uid
        self.select_ok = select_ok
        self.corrupt_level2 = corrupt_level2
        self.frames = []

    @staticmethod
    def _with_bcc(part):
        bcc = 0
        for b in part:
            bcc ^= b
        return list(part) + [bcc]

    def _level1(self):
        if len(self.uid) == 4:
            return self._with_bcc(self.uid)
        return self._with_bcc([0x88] + self.uid[:3])

    def MFRC522_Request(self, mode):
        return (self.MI_OK if self.uid else self.MI_ERR), 0x10

    def MFRC522_Anticoll(self):
        return self.MI_OK, self._level1()

    def Write_MFRC522(self, reg, val):
        pass

    def CalulateCRC(self, data):
        return [0xAA, 0xBB]

    def MFRC522_ToCard(self, command, frame):
        self.frames.append(list(frame))
        if frame[:2] == [0x93, 0x70]:
            if not self.select_ok or frame[2:7] != self._level1():
                return self.MI_ERR, [], 0
            sak = 0x04 if len(self.uid) > 4 else 0x08
            return self.MI_OK, [sak] + self.CalulateCRC([sak]), 0x18
        if frame == [0x95, 0x20]:
            data = self._with_bcc(self.uid[3:7])
            if self.corrupt_level2:
                data[4] ^= 0xFF
            return self.MI_OK, data, 40
        return self.MI_ERR, [], 0


def _reader(fake):
    reader = object.__new__(Mfrc522Reader)
    reader._reader = fake
    return reader


def test_four_byte_uid_is_read_unchanged():
    fake = FakeMfrc522([0xDE, 0xAD, 0xBE, 0xEF])
    assert _reader(fake).read_uid() == "DEADBEEF"
    assert fake.frames == []  # kein SELECT nötig, Verhalten wie bisher


def test_seven_byte_ntag_uid_is_read_completely():
    fake = FakeMfrc522([0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0x80])
    assert _reader(fake).read_uid() == "04A1B2C3D4E580"
    assert fake.frames[0][:2] == [0x93, 0x70]
    assert fake.frames[0][-2:] == [0xAA, 0xBB]  # CRC angehängt
    assert fake.frames[1] == [0x95, 0x20]


def test_two_ntags_with_same_prefix_get_different_uids():
    a = _reader(FakeMfrc522([0x04, 0xA1, 0xB2, 0x01, 0x02, 0x03, 0x04])).read_uid()
    b = _reader(FakeMfrc522([0x04, 0xA1, 0xB2, 0x09, 0x08, 0x07, 0x06])).read_uid()
    assert a != b


def test_failed_select_or_bad_checksum_reads_nothing():
    uid = [0x04, 0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0x80]
    assert _reader(FakeMfrc522(uid, select_ok=False)).read_uid() is None
    assert _reader(FakeMfrc522(uid, corrupt_level2=True)).read_uid() is None


def test_no_tag_reads_none():
    assert _reader(FakeMfrc522(None)).read_uid() is None


def test_legacy_uid_for():
    assert repository.legacy_uid_for("04A1B2C3D4E580") == "8804A1B2"
    assert repository.legacy_uid_for("DEADBEEF") is None


def test_old_short_uid_assignments_move_to_full_uid(config):
    story = repository.create_story("Die Maus", uid="8804A1B2")
    repository.save_playback_state("8804A1B2", 3, 12.5)
    repository.set_function_tag("8804FFFF", "volume_up")

    assert repository.migrate_legacy_uid("04A1B2C3D4E580") is True
    assert repository.get_story(story.id).uid == "04A1B2C3D4E580"
    assert repository.get_playback_state("04A1B2C3D4E580") == (3, 12.5)
    assert repository.get_story_by_uid("8804A1B2") is None

    # Zweiter Chip mit gleicher alter Kurz-Kennung: Zuweisung ist schon weg
    assert repository.migrate_legacy_uid("04A1B2999999FF") is False

    assert repository.migrate_legacy_uid("04FFFF00000000") is True
    assert repository.get_function_tag("04FFFF00000000") == "volume_up"


def test_migration_never_overwrites_a_known_full_uid(config):
    old = repository.create_story("Alt", uid="8804A1B2")
    new = repository.create_story("Neu", uid="04A1B2C3D4E580")
    assert repository.migrate_legacy_uid("04A1B2C3D4E580") is False
    assert repository.get_story(old.id).uid == "8804A1B2"
    assert repository.get_story(new.id).uid == "04A1B2C3D4E580"


def test_scanning_ntag_plays_story_assigned_under_old_short_uid(config):
    config.rfid.poll_interval = 0.01
    media = config.media_dir
    story = repository.create_story("Die Maus", uid="8804A1B2")
    story_dir = media / str(story.id)
    story_dir.mkdir(parents=True)
    (story_dir / "01.mp3").write_bytes(b"fake")
    repository.add_track(story.id, 0, "01.mp3", "Track 1", 60.0)

    engine = Engine(config)
    engine.start()
    try:
        engine.simulate_scan("04A1B2C3D4E580")
        time.sleep(0.15)
        assert engine.get_state()["story"]["id"] == story.id
        assert repository.get_story(story.id).uid == "04A1B2C3D4E580"
    finally:
        engine.stop()


def test_ten_byte_uid_is_not_supported_and_reads_none():
    # Level 2 beginnt wieder mit dem Cascade-Tag 0x88 (Cascade Level 3 folgt).
    uid = [0x04, 0xA1, 0xB2, 0x88, 0xD4, 0xE5, 0x80, 0x11, 0x22, 0x33]
    assert _reader(FakeMfrc522(uid)).read_uid() is None


def test_parent_tag_under_old_short_uid_is_not_taken_over(config):
    # Sicherheit: Die Kurz-Kennung ist nicht eindeutig - ein beliebiger Chip
    # derselben Charge darf nicht automatisch zum Login-Chip werden.
    repository.add_parent_tag("8804A1B2", "Mama")
    assert repository.migrate_legacy_uid("04A1B2C3D4E580") is False
    assert repository.is_parent_tag("04A1B2C3D4E580") is False


def test_stale_playback_state_does_not_block_migration(config):
    story = repository.create_story("Die Maus", uid="8804A1B2")
    repository.save_playback_state("8804A1B2", 2, 30.0)
    repository.save_playback_state("04A1B2C3D4E580", 9, 99.0)  # Altlast
    assert repository.migrate_legacy_uid("04A1B2C3D4E580") is True
    assert repository.get_story(story.id).uid == "04A1B2C3D4E580"
    assert repository.get_playback_state("04A1B2C3D4E580") == (2, 30.0)


def test_legacy_uid_for_rejects_non_hex():
    assert repository.legacy_uid_for("ZZA1B2C3D4E580") is None


def test_migration_in_running_loop_with_tag_left_on_reader(config):
    config.rfid.poll_interval = 0.01
    story = repository.create_story("Die Maus", uid="8804A1B2")
    story_dir = config.media_dir / str(story.id)
    story_dir.mkdir(parents=True)
    (story_dir / "01.mp3").write_bytes(b"fake")
    repository.add_track(story.id, 0, "01.mp3", "Track 1", 60.0)

    engine = Engine(config)
    engine.start()
    try:
        engine.simulate_scan("04A1B2C3D4E580", hold_seconds=5)
        time.sleep(0.4)  # viele Polls mit liegendem Chip
        assert engine.get_state()["story"]["id"] == story.id
        assert repository.get_story(story.id).uid == "04A1B2C3D4E580"
        assert repository.get_story_by_uid("8804A1B2") is None
    finally:
        engine.stop()
