from __future__ import annotations

import logging
import sys
from typing import Optional
from unittest.mock import patch

logger = logging.getLogger("owlbox.rfid")

# ISO/IEC 14443-3 Typ A
CASCADE_TAG = 0x88            # erstes Byte auf Level 1, wenn die UID länger als 4 Byte ist
SEL_CL1 = 0x93                # SELECT/ANTICOLLISION Cascade Level 1
SEL_CL2 = 0x95                # SELECT/ANTICOLLISION Cascade Level 2
SAK_CASCADE_INCOMPLETE = 0x04  # SAK-Bit: UID geht auf dem nächsten Level weiter


def _hex(data) -> str:
    return "".join(f"{b:02X}" for b in data)


class Mfrc522Reader:
    """Wraps the MFRC522 RC522 SPI reader (mfrc522 PyPI package) over the
    Pi's real hardware SPI0 bus (bus=0, device=0/CE0), with only the reset
    pin driven via `lgpio` rather than `RPi.GPIO` - see docs/hardware.md:

    - SPI0 is free on this project's standard hardware. The official 7" DSI
      display doesn't use SPI0 at all (unlike the older 3.5" SPI display
      this project used to target, whose overlay claimed both of SPI0's
      chip-selects), and SPI1 sits on the exact GPIOs (18/19/20/21) the
      HiFiBerry uses for I2S audio, so it stays off limits.
      `scripts/install.sh` enables the bus (`dtparam=spi=on`) as part of the
      rfid stage.
    - `RPi.GPIO` and gpiozero's `lgpio` pin factory (needed by the
      buttons/encoders, see owlbox/controls/gpio_controls.py) cannot coexist
      in the same process on current Raspberry Pi OS kernels - confirmed on
      real hardware, RPi.GPIO ends up claiming GPIO lines process-wide as
      soon as it's used at all, which then makes gpiozero's lgpio pin
      factory fail with "GPIO busy" on completely unrelated pins. The
      `mfrc522` package only touches `RPi.GPIO` for the reset pin (the SPI
      data lines go through the kernel's `spidev`, not GPIO bit-banging), so
      only that one reference needs redirecting to `lgpio`.

    Wiring (BCM numbering, standard SPI0 pins otherwise unused by this
    project): SCK->GPIO11, MOSI->GPIO10, MISO->GPIO9, SDA/CS->GPIO8 (CE0),
    RST->rfid.reset_pin (default GPIO26), plus 3.3V and GND. Do not power
    the RC522 from 5V, it is a 3.3V-only module.
    """

    def __init__(self, rfid_config):
        from mfrc522 import MFRC522

        from .lgpio_compat import BCM, LgpioCompat

        self._gpio = LgpioCompat()
        # mfrc522.MFRC522.__init__() unconditionally does
        # `import RPi.GPIO as GPIO` (module-level in mfrc522/MFRC522.py) for
        # its reset-pin handling, which isn't overridable through its public
        # API. Patching it for the duration of this one call swaps in our
        # lgpio-backed GPIO without touching (or needing to vendor) the
        # register-level protocol logic that makes up the rest of
        # MFRC522.py. The SPI transport itself (`self.spi = spidev.SpiDev();
        # self.spi.open(bus, device)`) is left alone - it opens the real
        # kernel /dev/spidev0.0 device, no patching needed.
        mfrc522_module = sys.modules["mfrc522.MFRC522"]
        with patch.object(mfrc522_module, "GPIO", self._gpio):
            self._reader = MFRC522(
                bus=0,
                device=0,
                pin_mode=BCM,
                pin_rst=rfid_config.reset_pin,
            )

    def read_uid(self) -> Optional[str]:
        """Liest die vollständige UID: 4 Byte (MIFARE Classic) oder 7 Byte
        (NTAG213/215/216, MIFARE Ultralight - z. B. die Coin-Tags der
        Mini-CD-Hüllen).

        Das mfrc522-Paket kennt nur Cascade Level 1. Bei 7-Byte-Chips liefert
        das das Cascade-Tag 0x88 plus die ersten 3 UID-Bytes - früher wurde
        genau das als "UID" gespeichert, wodurch sich zwei NTAG-Chips nur in
        2 Byte unterschieden. Deshalb hier ISO 14443-3: Level 1 auswählen,
        dann Antikollision auf Level 2 für die restlichen 4 Byte.
        """
        reader = self._reader
        status, _tag_type = reader.MFRC522_Request(reader.PICC_REQIDL)
        if status != reader.MI_OK:
            return None
        status, level1 = reader.MFRC522_Anticoll()
        if status != reader.MI_OK or len(level1) < 5:
            return None
        if level1[0] != CASCADE_TAG:
            return _hex(level1[:4])

        sak = self._select(SEL_CL1, level1[:5])
        if sak is None or not sak & SAK_CASCADE_INCOMPLETE:
            return None
        level2 = self._anticoll(SEL_CL2)
        # 10-Byte-UIDs (Cascade Level 3) kommen bei Hörspiel-Chips praktisch
        # nicht vor und werden nicht unterstützt - lieber None als eine
        # falsche UID, die das Cascade-Tag 0x88 als UID-Byte enthält.
        if level2 is None or level2[0] == CASCADE_TAG:
            return None
        return _hex(level1[1:4] + level2[:4])

    def _anticoll(self, select_code: int) -> Optional[list]:
        """Antikollision auf dem angegebenen Cascade Level; 4 UID-Bytes + BCC."""
        reader = self._reader
        reader.Write_MFRC522(reader.BitFramingReg, 0x00)
        status, data, _bits = reader.MFRC522_ToCard(reader.PCD_TRANSCEIVE, [select_code, 0x20])
        if status != reader.MI_OK or len(data) != 5:
            return None
        if data[0] ^ data[1] ^ data[2] ^ data[3] != data[4]:
            return None
        return data

    def _select(self, select_code: int, uid_with_bcc: list) -> Optional[int]:
        """SELECT auf einem Cascade Level; gibt das SAK-Byte zurück."""
        reader = self._reader
        reader.Write_MFRC522(reader.BitFramingReg, 0x00)
        frame = [select_code, 0x70] + list(uid_with_bcc[:5])
        frame += reader.CalulateCRC(frame)
        status, data, bits = reader.MFRC522_ToCard(reader.PCD_TRANSCEIVE, frame)
        # Antwort: SAK + 2 Byte CRC = 24 Bit
        if status != reader.MI_OK or bits != 0x18 or len(data) < 3:
            return None
        # Der RC522 prüft die CRC der Antwort hier nicht selbst (RxCRCEn aus,
        # CRCErr wird von ToCard nicht ausgewertet) - eine gestörte SAK
        # würde sonst unbemerkt durchgehen.
        if list(reader.CalulateCRC([data[0]])) != list(data[1:3]):
            return None
        return data[0]

    def close(self) -> None:
        try:
            self._reader.spi.close()
        except Exception:  # pragma: no cover - best-effort hardware cleanup
            logger.exception("failed to close RC522 SPI handle")
        try:
            self._gpio.close_chip()
        except Exception:  # pragma: no cover - best-effort hardware cleanup
            logger.exception("failed to release RC522 GPIO chip handle")
