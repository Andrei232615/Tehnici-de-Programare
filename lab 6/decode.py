"""
Decoder universal de forensics.

Primeste un sir (sau, cu --fisier, calea unui fisier citit ca octeti),
recunoaste stratul de codare (url / hex / base64), il desface, iar
daca rezultatul e un XOR cu cheie de un octet sau un hash de parola,
incearca sa-l sparga.
"""

import re
import base64
import hashlib
import argparse
import json
from urllib.parse import unquote


# ---------------------------------------------------------------------------
# A1. Text si octeti
# ---------------------------------------------------------------------------

def demo_text_octeti():
    s = "Salut"
    b = s.encode()
    print(b, b[0])          # b"Salut" 83

    hexa = b.hex()
    print(hexa)
    refacut = bytes.fromhex(hexa)
    print(refacut == b)     # True


# ---------------------------------------------------------------------------
# A2. Recunoasterea stratului dupa forma
# ---------------------------------------------------------------------------

def ghici_strat(s):
    # ordinea conteaza: %xx (url) e cel mai specific, apoi hex, apoi base64
    if re.search(r"%[0-9A-Fa-f]{2}", s):
        return "url"
    if re.fullmatch(r"[0-9A-Fa-f]+", s) and len(s) % 2 == 0:
        return "hex"
    if re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s) and len(s) % 4 == 0:
        return "base64"
    return "necunoscut"


# ---------------------------------------------------------------------------
# A3. Desfacerea stratului recunoscut
# ---------------------------------------------------------------------------

def desfa(s):
    strat = ghici_strat(s)
    if strat == "base64":
        try:
            return strat, base64.b64decode(s)
        except Exception:
            return "necunoscut", s.encode()
    if strat == "hex":
        try:
            return strat, bytes.fromhex(s)
        except Exception:
            return "necunoscut", s.encode()
    if strat == "url":
        return strat, unquote(s).encode()
    return "necunoscut", s.encode()


# ---------------------------------------------------------------------------
# A4. Straturi multiple, intr-o bucla
# ---------------------------------------------------------------------------

def citibil(b):
    return len(b) > 0 and all(32 <= c < 127 for c in b)


def desfa_recursiv(val, max_incercari=8):
    """Desface repetat pana iese text citibil sau se opresc incercarile."""
    for _ in range(max_incercari):
        strat, b = desfa(val)
        if citibil(b):
            return strat, b
        try:
            val = b.decode()
        except UnicodeDecodeError:
            # nu mai putem continua bucla pe text; raman la ultimii octeti
            return strat, b
    return strat, b


# ---------------------------------------------------------------------------
# A5. Spargerea unui XOR cu cheie de un octet
# ---------------------------------------------------------------------------

def sparge_xor(cale="probe/xor.bin"):
    date = open(cale, "rb").read()
    rezultate = []
    for k in range(256):
        clar = bytes(b ^ k for b in date)
        if citibil(clar):
            rezultate.append((k, clar))
    return rezultate


# ---------------------------------------------------------------------------
# A6. Spargerea unui hash prin dictionar
# ---------------------------------------------------------------------------

ALGORITM_DUPA_LUNGIME = {32: "md5", 40: "sha1", 64: "sha256"}


def sparge_hash(cale_hashuri="probe/hashuri.txt", cale_wordlist="probe/wordlist.txt"):
    tinta = open(cale_hashuri).readline().strip()
    algoritm = ALGORITM_DUPA_LUNGIME.get(len(tinta))
    if algoritm is None:
        return None, None, None

    for cuv in open(cale_wordlist, encoding="latin1"):
        cuv = cuv.strip()
        h = hashlib.new(algoritm, cuv.encode())
        if h.hexdigest() == tinta:
            return tinta, algoritm, cuv
    return tinta, algoritm, None


# ---------------------------------------------------------------------------
# A7. argparse + fisa JSON
# ---------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Decoder universal de straturi")
    p.add_argument("intrare", help="sir de decodat, sau cale catre fisier (cu --fisier)")
    p.add_argument("--fisier", action="store_true", help="trateaza 'intrare' ca o cale de fisier")
    a = p.parse_args()

    if a.fisier:
        date = open(a.intrare, "rb").read()
        # pentru un fisier, incercam XOR brute-force daca nu e deja citibil
        if citibil(date):
            strat, rezultat = "brut", date
        else:
            candidati = [(k, bytes(b ^ k for b in date)) for k in range(256)]
            citibile = [(k, c) for k, c in candidati if citibil(c)]
            if citibile:
                k, rezultat = citibile[0]
                strat = f"xor(cheie={k})"
            else:
                strat, rezultat = "necunoscut", date
    else:
        strat, rezultat = desfa_recursiv(a.intrare)

    try:
        rezultat_text = rezultat.decode()
    except UnicodeDecodeError:
        rezultat_text = rezultat.hex()

    fisa = {"strat": strat, "rezultat": rezultat_text}
    print(fisa)

    with open("arsenal/forensics/fisa.json", "w", encoding="utf-8") as f:
        json.dump(fisa, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
