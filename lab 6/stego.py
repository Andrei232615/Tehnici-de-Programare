"""
Steganografie LSB: ascunde si dezvaluie un mesaj in ultimii biti ai pixelilor.
"""

from PIL import Image


# ---------------------------------------------------------------------------
# B5. Ascunzi un mesaj prin LSB
# ---------------------------------------------------------------------------

def ascunde(cale_poza_gazda, mesaj_bytes, cale_iesire="stego.png"):
    img = Image.open(cale_poza_gazda).convert("RGB")
    px = list(img.getdata())

    # terminator: un octet 0x00 ca sa stim unde se opreste mesajul la citire
    mesaj = mesaj_bytes + b"\x00"
    biti = "".join(f"{x:08b}" for x in mesaj)

    if len(biti) > len(px) * 3:
        raise ValueError("mesajul e prea lung pentru aceasta poza")

    px_nou = []
    idx_bit = 0
    for (r, g, b) in px:
        canale = [r, g, b]
        for i in range(3):
            if idx_bit < len(biti):
                bit = int(biti[idx_bit])
                canale[i] = (canale[i] & ~1) | bit
                idx_bit += 1
        px_nou.append(tuple(canale))

    img.putdata(px_nou)
    img.save(cale_iesire)
    print("mesaj ascuns in", cale_iesire)


# ---------------------------------------------------------------------------
# B6. Dezvalui mesajul inapoi
# ---------------------------------------------------------------------------

def dezvaluie(cale_stego):
    px = list(Image.open(cale_stego).convert("RGB").getdata())

    biti = ""
    for (r, g, b) in px:
        biti += str(r & 1)
        biti += str(g & 1)
        biti += str(b & 1)

    octeti = bytearray()
    for i in range(0, len(biti) - 7, 8):
        octet = int(biti[i:i + 8], 2)
        if octet == 0:
            break
        octeti.append(octet)

    mesaj = bytes(octeti).decode(errors="replace")
    print("mesaj gasit:", mesaj)
    return mesaj


if __name__ == "__main__":
    ascunde("probe/foto.jpg", b"FLAG{ascuns_in_pixeli}")
    dezvaluie("stego.png")
