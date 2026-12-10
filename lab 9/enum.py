"""
enum.py - aduna constatarile de privesc (SUID, sudo, cron) dintr-un folder
de capturi, le aseaza in colectiile potrivite si scoate un raport JSON.
"""

import argparse
import json
import os


# ---------------------------------------------------------------------------
# A1. Scheletul si prima lista
# ---------------------------------------------------------------------------

def citeste_linii(cale):
    with open(cale, encoding="utf-8") as f:
        return [
            ln.strip()
            for ln in f
            if ln.strip() and not ln.strip().startswith("#")
        ]


# ---------------------------------------------------------------------------
# A2. Nume unice: de la lista la multime
# ---------------------------------------------------------------------------

def nume(cale):
    return cale.rsplit("/", 1)[-1]


# ---------------------------------------------------------------------------
# A3. Constatarile SUID: lista de dictionare
# ---------------------------------------------------------------------------

GTFO = {"find", "vim.basic", "vim", "nmap", "cp", "bash",
        "less", "awk", "python3", "perl"}


def suid_constatari(cale):
    cai = citeste_linii(cale)
    unice = sorted(set(cai))
    return [
        {
            "cale": c,
            "nume": nume(c),
            "risc": "mare" if nume(c) in GTFO else "normal",
        }
        for c in unice
    ]


# ---------------------------------------------------------------------------
# A4. sudo si cron: tuplul si gruparea
# ---------------------------------------------------------------------------

def sudo_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        user, drept = ln.split(" : ", 1)   # despachetare in tuplu
        out.append({
            "user": user.strip(),
            "drept": drept.strip(),
            "risc": "mare" if "NOPASSWD" in drept else "normal",
        })
    return out


def cron_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        campuri = ln.split()
        user = campuri[5]
        comanda = " ".join(campuri[6:])
        out.append({"user": user, "comanda": comanda})
    return out


def enumereaza(d):
    return {
        "suid": suid_constatari(os.path.join(d, "suid.txt")),
        "sudo": sudo_constatari(os.path.join(d, "sudo.txt")),
        "cron": cron_constatari(os.path.join(d, "crontab.txt")),
    }


# ---------------------------------------------------------------------------
# A5. Raportul: JSON si rezumat pe categorii
# ---------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser()
    p.add_argument("capturi")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    raport = enumereaza(a.capturi)

    if a.json:
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return

    for categorie, lista in raport.items():
        mari = [c for c in lista if c.get("risc") == "mare"]
        print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")

    utilizatori_sudo = {c["user"] for c in raport["sudo"]}
    utilizatori_cron = {c["user"] for c in raport["cron"]}
    utilizatori = sorted(utilizatori_sudo | utilizatori_cron)
    print("utilizatori implicati:", ", ".join(utilizatori))

    with open("enum.json", "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Raport salvat in enum.json")


if __name__ == "__main__":
    main()
