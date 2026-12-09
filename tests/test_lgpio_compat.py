import sys
import types

import pytest


def _make_fake_lgpio():
    fake = types.ModuleType("lgpio")
    fake.calls = []
    fake._values = {}
    next_handle = [0]

    def gpiochip_open(chip):
        fake.calls.append(("gpiochip_open", chip))
        handle = next_handle[0]
        next_handle[0] += 1
        return handle

    def gpio_claim_output(handle, pin, level):
        fake.calls.append(("gpio_claim_output", handle, pin, level))
        fake._values[(handle, pin)] = level

    def gpio_claim_input(handle, pin):
        fake.calls.append(("gpio_claim_input", handle, pin))

    def gpio_write(handle, pin, value):
        fake.calls.append(("gpio_write", handle, pin, value))
        fake._values[(handle, pin)] = value

    def gpio_read(handle, pin):
        fake.calls.append(("gpio_read", handle, pin))
        return fake._values.get((handle, pin), 0)

    def gpio_free(handle, pin):
        fake.calls.append(("gpio_free", handle, pin))

    def gpiochip_close(handle):
        fake.calls.append(("gpiochip_close", handle))

    fake.gpiochip_open = gpiochip_open
    fake.gpio_claim_output = gpio_claim_output
    fake.gpio_claim_input = gpio_claim_input
    fake.gpio_write = gpio_write
    fake.gpio_read = gpio_read
    fake.gpio_free = gpio_free
    fake.gpiochip_close = gpiochip_close
    return fake


@pytest.fixture
def fake_lgpio(monkeypatch):
    """Installs a fake `lgpio` module before owlbox.rfid.lgpio_compat is
    imported - real `lgpio` is a Pi-only C extension, not installed here."""
    fake = _make_fake_lgpio()
    monkeypatch.setitem(sys.modules, "lgpio", fake)
    monkeypatch.delitem(sys.modules, "owlbox.rfid.lgpio_compat", raising=False)
    return fake


def test_setup_claims_output_pin_with_initial_level(fake_lgpio):
    from owlbox.rfid.lgpio_compat import LgpioCompat

    gpio = LgpioCompat()
    gpio.setup(4, gpio.OUT, initial=gpio.HIGH)

    assert ("gpio_claim_output", 0, 4, 1) in fake_lgpio.calls


def test_setup_claims_input_pin(fake_lgpio):
    from owlbox.rfid.lgpio_compat import LgpioCompat

    gpio = LgpioCompat()
    gpio.setup(15, gpio.IN)

    assert ("gpio_claim_input", 0, 15) in fake_lgpio.calls


def test_output_and_input_round_trip_through_the_same_backing_store(fake_lgpio):
    from owlbox.rfid.lgpio_compat import LgpioCompat

    gpio = LgpioCompat()
    gpio.setup(4, gpio.OUT)
    gpio.output(4, 1)

    assert gpio.input(4) == 1


def test_repeated_setup_frees_before_reclaiming(fake_lgpio):
    # Matches RPi.GPIO's own leniency: re-setup of an already-claimed pin is
    # a warning there, not an error - lgpio itself would raise 'GPIO busy'
    # on a double-claim, so LgpioCompat must free first.
    from owlbox.rfid.lgpio_compat import LgpioCompat

    gpio = LgpioCompat()
    gpio.setup(4, gpio.OUT)
    gpio.setup(4, gpio.OUT)

    relevant = [c for c in fake_lgpio.calls if c[0] in ("gpio_claim_output", "gpio_free")]
    assert relevant == [
        ("gpio_claim_output", 0, 4, 0),
        ("gpio_free", 0, 4),
        ("gpio_claim_output", 0, 4, 0),
    ]


def test_close_chip_frees_every_claimed_pin_and_closes_the_handle(fake_lgpio):
    from owlbox.rfid.lgpio_compat import LgpioCompat

    gpio = LgpioCompat()
    gpio.setup(4, gpio.OUT)
    gpio.setup(15, gpio.IN)

    gpio.close_chip()

    freed = {c[2] for c in fake_lgpio.calls if c[0] == "gpio_free"}
    assert freed == {4, 15}
    assert ("gpiochip_close", 0) in fake_lgpio.calls


def test_explicit_chip_argument_bypasses_detection(fake_lgpio):
    # An explicit chip= always wins, no revision/gpiochip4 probing at all -
    # covers callers (tests, or a future manual override) that don't want
    # auto-detection.
    from owlbox.rfid.lgpio_compat import LgpioCompat

    LgpioCompat(chip=7)

    assert ("gpiochip_open", 7) in fake_lgpio.calls


def test_detect_chip_defaults_to_0_when_no_revision_is_readable(fake_lgpio, monkeypatch, tmp_path):
    # The sandbox/CI environment this test suite normally runs in has neither
    # /proc/device-tree nor a Pi-style /proc/cpuinfo - _legacy_chip() must
    # degrade to the historical default rather than raise.
    from owlbox import gpio_chip

    monkeypatch.setattr(gpio_chip, "_get_pi_revision", lambda: None)

    assert gpio_chip._legacy_chip() == 0


def test_detect_chip_picks_4_on_a_pi5_revision_when_gpiochip4_exists(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip

    # 0x17 in bits 4-11 is BCM2712 (Pi 5) in the new-style revision code -
    # the rest of the bits are arbitrary/don't matter for this check.
    monkeypatch.setattr(gpio_chip, "_get_pi_revision", lambda: 0xC04170)
    monkeypatch.setattr(gpio_chip.os.path, "exists", lambda path: path == "/dev/gpiochip4")

    assert gpio_chip._legacy_chip() == 4


def test_detect_chip_falls_back_to_0_on_pi5_if_gpiochip4_is_missing(fake_lgpio, monkeypatch):
    # Matches gpiozero's own guard: a kernel where the RP1 chip enumerates
    # back at gpiochip0 (no /dev/gpiochip4 node at all) must not still force
    # chip 4 just because the revision says Pi 5.
    from owlbox import gpio_chip

    monkeypatch.setattr(gpio_chip, "_get_pi_revision", lambda: 0xC04170)
    monkeypatch.setattr(gpio_chip.os.path, "exists", lambda path: False)

    assert gpio_chip._legacy_chip() == 0


def test_detect_chip_defaults_to_0_on_a_non_pi5_revision(fake_lgpio, monkeypatch):
    # 0x11 is a Pi 3B+ (BCM2837B0) - must never pick chip 4, even if
    # /dev/gpiochip4 happens to exist for some unrelated reason.
    from owlbox import gpio_chip

    monkeypatch.setattr(gpio_chip, "_get_pi_revision", lambda: 0xA020D3)
    monkeypatch.setattr(gpio_chip.os.path, "exists", lambda path: True)

    assert gpio_chip._legacy_chip() == 0


def test_get_pi_revision_reads_device_tree_first(fake_lgpio, monkeypatch, tmp_path):
    from owlbox import gpio_chip

    dt_path = tmp_path / "linux,revision"
    dt_path.write_bytes((0xC04170).to_bytes(4, "big"))

    real_open = open

    def fake_open(path, mode="r", *args, **kwargs):
        if path == "/proc/device-tree/system/linux,revision":
            return real_open(dt_path, mode, *args, **kwargs)
        raise AssertionError(f"unexpected open: {path}")

    monkeypatch.setattr(gpio_chip, "open", fake_open, raising=False)

    assert gpio_chip._get_pi_revision() == 0xC04170


def test_get_pi_revision_falls_back_to_cpuinfo(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip

    import io

    def fake_open(path, mode="r", *args, **kwargs):
        if path == "/proc/device-tree/system/linux,revision":
            raise FileNotFoundError(path)
        if path == "/proc/cpuinfo":
            return io.StringIO("Hardware\t: BCM2835\nRevision\t: c04170\n")
        raise AssertionError(f"unexpected open: {path}")

    monkeypatch.setattr(gpio_chip, "open", fake_open, raising=False)

    assert gpio_chip._get_pi_revision() == 0xC04170


def test_get_pi_revision_strips_the_overvolted_prefix_from_cpuinfo(fake_lgpio, monkeypatch):
    # Old-style 4-hex-digit revision "000d" (Pi Model B rev 2), overvolted -
    # "100" gets prepended ("100000d"); the real code is the last 4 chars.
    from owlbox import gpio_chip

    import io

    def fake_open(path, mode="r", *args, **kwargs):
        if path == "/proc/device-tree/system/linux,revision":
            raise FileNotFoundError(path)
        if path == "/proc/cpuinfo":
            return io.StringIO("Revision\t: 100000d\n")
        raise AssertionError(f"unexpected open: {path}")

    monkeypatch.setattr(gpio_chip, "open", fake_open, raising=False)

    assert gpio_chip._get_pi_revision() == 0x000D


def _fake_chips(fake, labels):
    """labels: {chip_nummer: label}; erweitert das Fake-lgpio um Chip-Infos."""
    opened = {}
    def gpiochip_open(chip):
        if chip not in labels:
            raise RuntimeError("can not open gpiochip")
        h = 100 + chip
        opened[h] = chip
        return h
    fake.gpiochip_open = gpiochip_open
    fake.gpio_get_chip_info = lambda h: (0, 54, f"gpiochip{opened[h]}", labels[opened[h]])
    fake.gpiochip_close = lambda h: None


def test_find_header_chip_by_label_on_new_pi5_kernel(fake_lgpio, monkeypatch):
    # So an echter Hardware gesehen (Pi 5, Kernel 6.12): nur gpiochip11..16,
    # kein 0 und kein 4 – der Chip der Stiftleiste muss über "pinctrl-rp1" gefunden werden.
    from owlbox import gpio_chip
    _fake_chips(fake_lgpio, {11: "gpio-brcmstb@107d508500", 12: "gpio-brcmstb@107d508520",
                             13: "gpio-brcmstb@107d517c00", 14: "gpio-brcmstb@107d517c20",
                             15: "pinctrl-rp1", 16: "rp1-xyz"})
    monkeypatch.setattr(gpio_chip, "_chip_numbers", lambda: [11, 12, 13, 14, 15, 16])
    assert gpio_chip.find_header_chip(refresh=True) == 15


def test_find_header_chip_prefers_rp1_over_bcm(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    _fake_chips(fake_lgpio, {0: "pinctrl-bcm2711", 4: "pinctrl-rp1"})
    monkeypatch.setattr(gpio_chip, "_chip_numbers", lambda: [0, 4])
    assert gpio_chip.find_header_chip(refresh=True) == 4


def test_find_header_chip_pi4_label(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    _fake_chips(fake_lgpio, {0: "pinctrl-bcm2711", 1: "raspberrypi-exp-gpio"})
    monkeypatch.setattr(gpio_chip, "_chip_numbers", lambda: [0, 1])
    assert gpio_chip.find_header_chip(refresh=True) == 0


def test_find_header_chip_falls_back_to_legacy_rule(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    monkeypatch.setattr(gpio_chip, "_chip_numbers", lambda: [])
    monkeypatch.setattr(gpio_chip, "_legacy_chip", lambda: 7)
    assert gpio_chip.find_header_chip(refresh=True) == 7


def test_lgpio_compat_opens_the_detected_chip(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    monkeypatch.setattr(gpio_chip, "find_header_chip", lambda refresh=False: 15)
    from owlbox.rfid.lgpio_compat import LgpioCompat
    LgpioCompat()
    assert ("gpiochip_open", 15) in fake_lgpio.calls


@pytest.fixture(autouse=True)
def _reset_chip_cache():
    import owlbox.gpio_chip as gc
    gc._cached = None
    yield
    gc._cached = None


def _fake_gpiozero(monkeypatch, honours_chip=True, fails=False):
    gz = types.ModuleType("gpiozero")
    pins = types.ModuleType("gpiozero.pins")
    lg = types.ModuleType("gpiozero.pins.lgpio")

    class Device:
        pin_factory = None

    class LGPIOFactory:
        closed = []

        def __init__(self, chip=None):
            if fails:
                raise RuntimeError("can not open gpiochip")
            self.chip = chip if honours_chip else 4

        def close(self):
            LGPIOFactory.closed.append(self.chip)

    gz.Device = Device
    lg.LGPIOFactory = LGPIOFactory
    monkeypatch.setitem(sys.modules, "gpiozero", gz)
    monkeypatch.setitem(sys.modules, "gpiozero.pins", pins)
    monkeypatch.setitem(sys.modules, "gpiozero.pins.lgpio", lg)
    return Device, LGPIOFactory


def test_use_for_gpiozero_sets_factory_on_detected_chip(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    monkeypatch.setattr(gpio_chip, "find_header_chip", lambda refresh=False: 15)
    Device, _ = _fake_gpiozero(monkeypatch)
    gpio_chip.use_for_gpiozero()
    assert Device.pin_factory.chip == 15


def test_use_for_gpiozero_keeps_default_if_gpiozero_ignores_chip(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    monkeypatch.setattr(gpio_chip, "find_header_chip", lambda refresh=False: 15)
    Device, F = _fake_gpiozero(monkeypatch, honours_chip=False)
    gpio_chip.use_for_gpiozero()
    assert Device.pin_factory is None
    assert 4 in F.closed


def test_use_for_gpiozero_does_not_crash_if_factory_fails(fake_lgpio, monkeypatch):
    from owlbox import gpio_chip
    monkeypatch.setattr(gpio_chip, "find_header_chip", lambda refresh=False: 15)
    Device, _ = _fake_gpiozero(monkeypatch, fails=True)
    gpio_chip.use_for_gpiozero()
    assert Device.pin_factory is None
