"""Findet den gpiochip, an dem die 40-polige Stiftleiste hängt.

Früher wurde fest Chip 0 bzw. auf dem Pi 5 Chip 4 genommen (so macht es auch
gpiozero selbst). Auf neueren Kerneln (z. B. 6.12 auf dem Pi 5) heißen die
Chips aber anders, z. B. gpiochip11 bis gpiochip16 – dann scheitert beides mit
"can not open gpiochip" (an echter Hardware so beobachtet, Dezember 2026).

Deshalb wird hier der Chip über seinen Namen (Label) gesucht:
- Pi 5: "pinctrl-rp1" (RP1-Southbridge, an der die Stiftleiste hängt)
- Pi 4: "pinctrl-bcm2711", Pi 3 und älter: "pinctrl-bcm2835"
Nur wenn kein bekannter Name gefunden wird, gilt die alte Regel (4 auf dem
Pi 5, sonst 0).

RFID-Leser (owlbox/rfid/lgpio_compat.py) und gpiozero (Taster, Encoder,
Hintergrundbeleuchtung) MÜSSEN denselben Chip benutzen, sonst bedeuten
dieselben GPIO-Nummern verschiedene Pins. Darum gibt es genau diese eine
Funktion für beide.
"""
from __future__ import annotations

import glob
import logging
import os
import re

logger = logging.getLogger(__name__)

HEADER_LABELS = ("pinctrl-rp1", "pinctrl-bcm2711", "pinctrl-bcm2835")
_PI5_SOC_CODE = 0x17
_cached: "int | None" = None


def _get_pi_revision() -> "int | None":
    try:
        with open("/proc/device-tree/system/linux,revision", "rb") as f:
            return int.from_bytes(f.read(4), "big")
    except OSError:
        pass
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("Revision"):
                    revision = line.split(":")[1].strip().lower()
                    if revision.startswith("100"):  # "overvolted" marker prefix
                        revision = revision[-4:]
                    return int(revision, 16)
    except (OSError, ValueError):
        pass
    return None


def _legacy_chip() -> int:
    revision = _get_pi_revision()
    if revision is not None and (revision & 0xFF0) >> 4 == _PI5_SOC_CODE and os.path.exists("/dev/gpiochip4"):
        return 4
    return 0


def _chip_numbers() -> list[int]:
    nums = []
    for path in glob.glob("/dev/gpiochip*"):
        m = re.fullmatch(r"/dev/gpiochip(\d+)", path)
        if m:
            nums.append(int(m.group(1)))
    return sorted(nums)


def _label_of(lgpio, chip: int) -> "str | None":
    try:
        handle = lgpio.gpiochip_open(chip)
    except Exception:  # kein Zugriff oder kein echter GPIO-Chip
        return None
    try:
        info = lgpio.gpio_get_chip_info(handle)  # (status, lines, name, label)
        return str(info[3]) if len(info) > 3 else None
    except Exception:
        return None
    finally:
        try:
            lgpio.gpiochip_close(handle)
        except Exception:
            pass


def find_header_chip(refresh: bool = False) -> int:
    """Nummer des gpiochips der 40-poligen Stiftleiste."""
    global _cached
    if _cached is not None and not refresh:
        return _cached
    chip = None
    try:
        import lgpio
    except ImportError:
        lgpio = None
    if lgpio is not None:
        labels = {n: _label_of(lgpio, n) for n in _chip_numbers()}
        for wanted in HEADER_LABELS:
            for n, label in labels.items():
                if label == wanted:
                    chip = n
                    break
            if chip is not None:
                break
        if chip is None and labels:
            logger.warning("kein bekannter GPIO-Chip gefunden (%s), nehme alte Regel", labels)
    if chip is None:
        chip = _legacy_chip()
    logger.info("GPIO-Stiftleiste: /dev/gpiochip%d", chip)
    _cached = chip
    return chip


def use_for_gpiozero() -> None:
    """Stellt gpiozero auf denselben Chip ein (vor dem ersten Button/Encoder aufrufen).

    Erst gpiozero ab 2.0.1.post1 beachtet LGPIOFactory(chip=...); ältere Versionen
    öffnen trotzdem Chip 0/4. Darum wird nach dem Anlegen geprüft, ob wirklich der
    gewünschte Chip offen ist – sonst bleibt gpiozero bei seiner eigenen Auswahl
    (z. B. RPiGPIOFactory über rpi-lgpio), statt abzustürzen.
    """
    chip = find_header_chip()
    os.environ.setdefault("RPI_LGPIO_CHIP", str(chip))   # rpi-lgpio nimmt dann denselben Chip
    try:
        from gpiozero import Device
        from gpiozero.pins.lgpio import LGPIOFactory
    except ImportError:
        return
    current = Device.pin_factory
    if isinstance(current, LGPIOFactory) and getattr(current, "chip", None) == chip:
        return
    try:
        factory = LGPIOFactory(chip=chip)
    except Exception:
        logger.exception("gpiozero: LGPIOFactory für gpiochip%d nicht möglich, nehme gpiozero-Standard", chip)
        return
    if getattr(factory, "chip", chip) != chip:
        logger.warning("gpiozero ist zu alt und ignoriert chip=%d (öffnet %s) – bitte gpiozero >= 2.0.1.post3",
                       chip, getattr(factory, "chip", "?"))
        try:
            factory.close()
        except Exception:
            pass
        return
    # Eine vorhandene Factory nicht schließen: Geräte, die sie schon benutzen, liefen sonst ins Leere.
    Device.pin_factory = factory
