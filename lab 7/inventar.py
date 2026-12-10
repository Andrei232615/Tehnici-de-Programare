"""
inventar.py - citeste o lista de tinte (adresa, port, serviciu), le grupeaza
pe servicii si scoate adresele cu portul peste un prag, intr-un raport JSON.
"""

import argparse
import json


def citeste_tinte(cale):
    with open(cale, encoding="utf-8") as f:
        brut = json.load(f)

    valide = []
    for t in brut:
        try:
            port = int(t["port"])
        except ValueError:
            print(f"tinta sarita: port invalid {t['port']!r}")
            continue
        valide.append({**t, "port": port})

    print(f"{len(brut)} tinte citite, {len(brut) - len(valide)} tinta sarita")
    return valide


def pe_servicii(tinte):
    grupuri = {}
    for t in tinte:
        serviciu = t.get("serviciu", "necunoscut")
        grupuri.setdefault(serviciu, []).append(t["port"])

    for serviciu in sorted(grupuri):
        print(f"{serviciu}: {grupuri[serviciu]}")
    return grupuri


def peste_prag(tinte, prag):
    return [t["adresa"] for t in tinte if t["port"] > prag]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tinte", nargs="?", default="tinte.json")
    p.add_argument("--prag", type=int, default=1024)
    a = p.parse_args()

    tinte = citeste_tinte(a.tinte)
    servicii = pe_servicii(tinte)
    adrese = peste_prag(tinte, a.prag)
    print(f"adrese peste prag ({a.prag}):", adrese)

    raport = {
        "servicii": servicii,
        "peste_prag": adrese,
        "prag_folosit": a.prag,
    }
    with open("raport_inventar.json", "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Raport salvat in raport_inventar.json")


if __name__ == "__main__":
    main()
