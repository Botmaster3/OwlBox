"""Absicherung des Lötplan-Generators (scripts/loetplan): Pin-Belegung und Kabelbaum."""
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts" / "loetplan"))

import build_loetplan as bl  # noqa: E402
import harness  # noqa: E402

AMP_PINS = {3, 5, 7, 8, 10, 12, 35, 38, 40}
EXPECTED_SPLICE_PINS = {17, 30}  # 3,3 V der Encoder (S1) und GND der Taster (S2)


def _device_pins():
    return [(d["id"], w[0], w[1]) for d in bl.DEVICES for w in d["wires"] if w[1] is not None]


def _x1_pins():
    return [e[1] for w in harness.WIRES for e in (w[1], w[2]) if e[0] == "X1"]


def _wire(dev_id, name):
    dev = next(d for d in bl.DEVICES if d["id"] == dev_id)
    return next(w for w in dev["wires"] if w[0] == name)


@pytest.fixture(scope="module")
def html(tmp_path_factory):
    out = tmp_path_factory.mktemp("loetplan") / "plan.html"
    orig = bl.OUT, bl.REPO_ROOT
    bl.OUT, bl.REPO_ROOT = out, out.parent  # build() soll die echte Doku nicht überschreiben
    try:
        bl.build()
    finally:
        bl.OUT, bl.REPO_ROOT = orig
    return out.read_text(encoding="utf-8")


def test_keine_ader_auf_amp2_pins():
    assert not AMP_PINS & {p for _, _, p in _device_pins()}
    assert not AMP_PINS & set(_x1_pins())


def test_pins_in_devices_nur_spleisse_doppelt():
    counts = Counter(p for _, _, p in _device_pins())
    assert {p for p, n in counts.items() if n > 1} == EXPECTED_SPLICE_PINS
    assert all(1 <= p <= 40 for p in counts)


def test_x1_pin_je_hoechstens_einmal():
    assert all(n == 1 for n in Counter(_x1_pins()).values())


def test_harness_und_devices_konsistent():
    assert set(_x1_pins()) == {p for _, _, p in _device_pins()}


def test_feste_zuordnungen():
    assert _wire("next", "Kontakt B")[1] == 30
    assert _wire("prev", "Kontakt B")[1] == 30
    assert _wire("vol", "+")[1] == 17
    assert _wire("bright", "+")[1] == 17
    assert _wire("rfid", "3.3V")[1] == 1
    w = {(a, b) for _, a, b, *_ in harness.WIRES}
    assert (("X1", 30), ("S2", None)) in w
    assert (("X1", 17), ("S1", None)) in w
    assert (("X1", 1), ("X4", "3.3V")) in w


def test_keine_referenz_auf_x2_oder_s3_bis_s6(html):
    pat = re.compile(r"\b(X2|S[3-6])\b")
    assert "X2" not in harness.CONNECTORS
    ends = [e[0] for w in harness.WIRES for e in (w[1], w[2])]
    assert not any(pat.fullmatch(e) for e in ends)
    assert not pat.search(" ".join(harness.CONNECTORS) + " ".join(harness.CONNECTORS.values()))
    assert not pat.search(" ".join(" ".join(s) for s in harness.SEGMENTS))
    assert not pat.search(html)
