"""
diferenta.py - compara SUID de pe masina de azi cu o imagine curata si
scoate, prin diferenta de multimi, ce a aparut nou si ce e periculos.
"""

import os

from arsenal.privesc.enum import citeste_linii, nume, GTFO

# "start/" e sub acelasi folder cu acest fisier (arsenal/privesc/start/).
# Folosim calea absoluta a scriptului, nu directorul curent, ca sa
# mearga la fel indiferent de unde il rulezi (direct sau cu -m).
START = os.path.join(os.path.dirname(os.path.abspath(__file__)), "start")


# ---------------------------------------------------------------------------
# B1. Doua multimi: curat si acum
# ---------------------------------------------------------------------------

def cai(fisier):
    return set(citeste_linii(fisier))


def main():
    baza = cai(os.path.join(START, "baza_suid.txt"))
    acum = cai(os.path.join(START, "suid.txt"))
    print("baza:", len(baza), " acum:", len(acum))

    # -----------------------------------------------------------------
    # B2. Diferenta: ce a aparut
    # -----------------------------------------------------------------
    noi = acum - baza
    print(len(noi), "SUID noi fata de sistemul curat")
    for c in sorted(noi):
        print(" ", c)

    # -----------------------------------------------------------------
    # B3. Dictionar de risc si filtrul final
    # -----------------------------------------------------------------
    risc = {nume(c): ("mare" if nume(c) in GTFO else "normal") for c in noi}
    periculoase = [c for c in sorted(noi) if nume(c) in GTFO]
    print("periculoase NOI:", periculoase)

    return baza, acum, noi, risc, periculoase


if __name__ == "__main__":
    main()
