#!/usr/bin/env python3
"""LinkedIn-Bild fuer Deine Gute Seite (1080x1350, Markenfarben).

Aufruf:
  python3 render_bild.py --out bild.png --label "FUN FACT #1" \
     --titel "Das Web wurde in der Schweiz erfunden." \
     --text "Ende 1990 lief am CERN bei Genf der erste Webserver der Welt." \
     --gross "1990" --quelle "Quelle: CERN" [--stil navy|hell]

--gross ist optional: eine grosse Zahl/ein kurzes Wort als Blickfang.
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HIER, "..", "..", "offerte", "generator")
FONTS = os.environ.get("DG_FONTS", os.path.join(GEN, "fonts"))
COIN = os.environ.get("DG_COIN", os.path.join(GEN, "assets", "coin.png"))

NAVY = (15, 27, 51); GOLD = (197, 161, 111); GOLD_HELL = (243, 235, 221)
WEISS = (255, 255, 255); GRAU = (91, 100, 117)
W, H = 1080, 1350; RAND = 90


def font(stil, size):
    name = {"bold": "Montserrat-Bold.ttf", "semi": "Montserrat-SemiBold.ttf",
            "med": "Montserrat-Medium.ttf", "reg": "Montserrat-Regular.ttf"}[stil]
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def umbrechen(draw, text, f, breite):
    zeilen = []
    for absatz in text.split("\n"):
        wort_zeile = ""
        for wort in absatz.split():
            probe = (wort_zeile + " " + wort).strip()
            if draw.textlength(probe, font=f) <= breite:
                wort_zeile = probe
            else:
                if wort_zeile:
                    zeilen.append(wort_zeile)
                wort_zeile = wort
        zeilen.append(wort_zeile)
    return zeilen


def passend(draw, text, stil, start, minimum, breite, max_hoehe, abstand=1.18):
    size = start
    while size >= minimum:
        f = font(stil, size)
        z = umbrechen(draw, text, f, breite)
        if len(z) * size * abstand <= max_hoehe:
            return f, z, int(size * abstand)
        size -= 4
    f = font(stil, minimum)
    return f, umbrechen(draw, text, f, breite), int(minimum * abstand)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--label", default="WUSSTEST DU?")
    p.add_argument("--titel", required=True)
    p.add_argument("--text", default="")
    p.add_argument("--gross", default="")
    p.add_argument("--quelle", default="")
    p.add_argument("--stil", default="navy", choices=["navy", "hell"])
    a = p.parse_args()

    bg, fg, sub, akzent = (NAVY, WEISS, GOLD_HELL, GOLD) if a.stil == "navy" else (GOLD_HELL, NAVY, GRAU, (160, 120, 70))
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    breite = W - 2 * RAND

    # Dekor: feiner Goldrahmen
    d.rounded_rectangle([36, 36, W - 36, H - 36], radius=28, outline=akzent, width=3)

    # Label-Pille
    fl = font("bold", 30)
    lw = d.textlength(a.label, font=fl)
    d.rounded_rectangle([RAND, 110, RAND + lw + 56, 170], radius=30, fill=akzent)
    d.text((RAND + 28, 140), a.label, font=fl, fill=NAVY if a.stil == "navy" else WEISS, anchor="lm")

    y = 230
    if a.gross:
        fg_gross, _, _ = passend(d, a.gross, "bold", 260, 120, breite, 280, 1.0)
        d.text((RAND - 6, y), a.gross, font=fg_gross, fill=akzent)
        bbox = d.textbbox((RAND - 6, y), a.gross, font=fg_gross)
        y = bbox[3] + 50

    # Titel
    platz_titel = (H - 330) - y - (260 if a.text else 0)
    ft, zt, lh = passend(d, a.titel, "bold", 84, 46, breite, platz_titel)
    for z in zt:
        d.text((RAND, y), z, font=ft, fill=fg)
        y += lh
    y += 30

    # Goldstrich
    d.rectangle([RAND, y, RAND + 120, y + 8], fill=akzent)
    y += 50

    if a.text:
        fx, zx, lhx = passend(d, a.text, "med", 44, 30, breite, (H - 300) - y, 1.35)
        for z in zx:
            d.text((RAND, y), z, font=fx, fill=sub)
            y += lhx

    # Fusszeile
    fy = H - 170
    # Monogramm (gleich wie im Composio-Workbench-Renderer)
    d.ellipse([RAND, fy - 10, RAND + 96, fy + 86], fill=GOLD)
    d.ellipse([RAND + 5, fy - 5, RAND + 91, fy + 81], outline=NAVY, width=2)
    d.text((RAND + 48, fy + 38), "DG", font=font("bold", 38), fill=NAVY, anchor="mm")
    d.text((RAND + 120, fy + 6), "Deine Gute Seite", font=font("bold", 36), fill=fg)
    d.text((RAND + 120, fy + 52), "deineguteseite.ch", font=font("med", 28), fill=akzent)
    if a.quelle:
        fq = font("reg", 22)
        d.text((W - RAND, fy + 66), a.quelle, font=fq, fill=sub, anchor="rs")

    img.save(a.out, "PNG", optimize=True)
    print(a.out)


if __name__ == "__main__":
    main()
