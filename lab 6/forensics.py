"""
Forensics pe fisiere: semnatura reala, text ascuns, EXIF/GPS, file carving.
"""

import re
from PIL import Image
from PIL.ExifTags import TAGS


# ---------------------------------------------------------------------------
# B1. Magic bytes: tipul real, nu extensia
# ---------------------------------------------------------------------------

SEMNATURI = {
    b"%PDF": "pdf",
    b"\x89PNG": "png",
    b"\xff\xd8": "jpeg",
    b"PK\x03\x04": "zip/docx",
}


def tip_real(cale):
    cap = open(cale, "rb").read(8)
    for semnatura, nume in SEMNATURI.items():
        if cap.startswith(semnatura):
            return nume
    return cap.hex()


# ---------------------------------------------------------------------------
# B2. strings: textul citibil dintr-un binar
# ---------------------------------------------------------------------------

def strings(cale, lungime_minima=4):
    date = open(cale, "rb").read()
    gasite = []
    for m in re.findall(rb"[ -~]{%d,}" % lungime_minima, date):
        text = m.decode()
        gasite.append(text)
        print(text)
    return gasite


# ---------------------------------------------------------------------------
# B3. Metadate EXIF si GPS dintr-o poza
# ---------------------------------------------------------------------------

def _dms_la_zecimal(dms, referinta):
    grade, minute, secunde = dms
    zecimal = float(grade) + float(minute) / 60 + float(secunde) / 3600
    if referinta in ("S", "W"):
        zecimal = -zecimal
    return zecimal


def citeste_exif_gps(cale):
    img = Image.open(cale)
    exif = img._getexif() or {}

    for id_tag, val in exif.items():
        print(TAGS.get(id_tag, id_tag), "=", val)

    gps_info = exif.get(34853)  # tag-ul GPSInfo
    if not gps_info:
        return None

    lat = gps_info.get(2)   # GPSLatitude
    lat_ref = gps_info.get(1)  # GPSLatitudeRef (N/S)
    lon = gps_info.get(4)   # GPSLongitude
    lon_ref = gps_info.get(3)  # GPSLongitudeRef (E/W)

    if not (lat and lon and lat_ref and lon_ref):
        return None

    latitudine = _dms_la_zecimal(lat, lat_ref)
    longitudine = _dms_la_zecimal(lon, lon_ref)
    print("GPS:", latitudine, longitudine)
    return latitudine, longitudine


# ---------------------------------------------------------------------------
# B4. File carving: scoti fisierul ascuns
# ---------------------------------------------------------------------------

def extrage_arhiva_ascunsa(cale, cale_iesire="gasit.zip"):
    date = open(cale, "rb").read()
    i = date.find(b"PK\x03\x04")
    if i != -1:
        with open(cale_iesire, "wb") as f:
            f.write(date[i:])
        print("arhiva extrasa de la octetul", i)
        return i
    print("nicio arhiva gasita")
    return -1


if __name__ == "__main__":
    print("--- B1: tip real ---")
    print(tip_real("probe/foto.jpg"))
    print(tip_real("probe/ascuns.png"))

    print("\n--- B2: strings ---")
    strings("probe/ascuns.png")

    print("\n--- B3: EXIF/GPS ---")
    citeste_exif_gps("probe/foto.jpg")

    print("\n--- B4: file carving ---")
    extrage_arhiva_ascunsa("probe/ascuns.png")
