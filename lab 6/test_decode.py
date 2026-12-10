import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from arsenal.forensics.decode import desfa, ghici_strat, citibil


def test_base64():
    strat, b = desfa("U2FsdXQ=")
    assert strat == "base64"
    assert b == b"Salut"


def test_hex():
    strat, b = desfa("48656c6c6f")
    assert strat == "hex"
    assert b == b"Hello"


def test_url():
    strat, b = desfa("%2Fetc")
    assert strat == "url"
    assert b == b"/etc"


def test_ghici_strat_necunoscut():
    assert ghici_strat("!!!") == "necunoscut"


def test_citibil():
    assert citibil(b"Salut") is True
    assert citibil(bytes([0, 1, 2])) is False
