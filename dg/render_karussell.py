#!/usr/bin/env python3
"""Instagram-Karussell fuer Deine Gute Seite (1080x1350 JPEG, Markenfarben).

Aufruf:  python3 render_karussell.py folien.json AUSGABE_ORDNER
Als Modul (Composio-Workbench): import dg_karussell; dg_karussell.render(spec, ordner)

folien.json:
{"stil": "navy",                      # navy oder hell (Grundton, Cover und CTA immer navy)
 "label": "GARAGEN",                  # Branche/Rubrik, als Pille auf dem Cover
 "folien": [
   {"typ": "cover", "titel": "...", "unter": "..."},
   {"typ": "text",  "titel": "...", "text": "..."},
   {"typ": "liste", "titel": "...", "punkte": ["...", "..."]},
   {"typ": "cta",   "titel": "...", "text": "...", "preis": "CHF 290 Setup · CHF 49 pro Monat"}
 ]}
Regeln: 6 bis 10 Folien, Cover max. ca. 8 Woerter, pro Folie max. 25 Woerter Text.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("DG_FONTS", os.path.join(HIER, "..", "..", "offerte", "generator", "fonts"))
NAVY = (15, 27, 51); GOLD = (197, 161, 111); GOLD_HELL = (243, 235, 221)
WEISS = (255, 255, 255); GRAU = (91, 100, 117); GOLD_DUNKEL = (160, 120, 70)
W, H = 1080, 1350; RAND = 120
HANDLE = "@deineguteseite_"


def font(stil, size):
    name = {"bold": "Montserrat-Bold.ttf", "semi": "Montserrat-SemiBold.ttf",
            "med": "Montserrat-Medium.ttf", "reg": "Montserrat-Regular.ttf"}[stil]
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def umbrechen(d, text, f, breite):
    zeilen = []
    for absatz in text.split("\n"):
        z = ""
        for wort in absatz.split():
            probe = (z + " " + wort).strip()
            if d.textlength(probe, font=f) <= breite:
                z = probe
            else:
                if z:
                    zeilen.append(z)
                z = wort
        zeilen.append(z)
    return zeilen


def passend(d, text, stil, start, minimum, breite, max_h, abstand=1.18):
    size = start
    while size > minimum:
        f = font(stil, size)
        z = umbrechen(d, text, f, breite)
        if len(z) * size * abstand <= max_h and all(d.textlength(x, font=f) <= breite for x in z):
            return f, z, int(size * abstand)
        size -= 4
    f = font(stil, minimum)
    return f, umbrechen(d, text, f, breite), int(minimum * abstand)


def farben(stil):
    if stil == "navy":
        return NAVY, WEISS, GOLD_HELL, GOLD
    return GOLD_HELL, NAVY, GRAU, GOLD_DUNKEL


def fuss(d, nr, total, fg, sub, akzent):
    y = H - 150
    d.ellipse([RAND, y, RAND + 70, y + 70], fill=GOLD)
    d.text((RAND + 35, y + 35), "DG", font=font("bold", 28), fill=NAVY, anchor="mm")
    d.text((RAND + 90, y + 35), HANDLE, font=font("semi", 30), fill=fg, anchor="lm")
    d.text((W - RAND, y + 35), f"{nr}/{total}", font=font("bold", 30), fill=akzent, anchor="rm")


def block(d, x, y, text, stil, start, minimum, breite, max_h, farbe, abstand=1.18):
    f, zeilen, lh = passend(d, text, stil, start, minimum, breite, max_h, abstand)
    for z in zeilen:
        d.text((x, y), z, font=f, fill=farbe)
        y += lh
    return y


def folie(spec, f, nr, total, y0=None):
    typ = f.get("typ", "text")
    stil = "navy" if typ in ("cover", "cta") else f.get("stil", spec.get("stil", "hell"))
    bg, fg, sub, akzent = farben(stil)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    breite = W - 2 * RAND
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=28, outline=akzent, width=3)
    unten = H - 200
    if typ == "cover":
        lab = spec.get("label", "")
        if lab:
            fl = font("bold", 30); lw = d.textlength(lab, font=fl)
            d.rounded_rectangle([RAND, 170, RAND + lw + 56, 230], radius=30, fill=akzent)
            d.text((RAND + 28, 200), lab, font=fl, fill=NAVY, anchor="lm")
        y = block(d, RAND, 300, f["titel"], "bold", 110, 60, breite, 560, fg, 1.1)
        y += 40
        d.rectangle([RAND, y, RAND + 140, y + 10], fill=akzent); y += 60
        if f.get("unter"):
            block(d, RAND, y, f["unter"], "med", 48, 34, breite, unten - y, sub, 1.3)
        d.text((W - RAND, unten - 10), "Wischen →", font=font("semi", 32), fill=akzent, anchor="rs")
    elif typ == "liste":
        y = block(d, RAND, y0 or 170, f["titel"], "bold", 72, 44, breite, 260, fg)
        y += 40
        punkte = f.get("punkte", [])
        fp, _, lh = passend(d, "\n".join(punkte), "semi", 46, 30, breite - 90, (unten - y) - len(punkte) * 40, 1.25)
        for p in punkte:
            d.ellipse([RAND, y + 8, RAND + 46, y + 54], fill=akzent)
            d.line([RAND + 12, y + 31, RAND + 21, y + 41, RAND + 35, y + 21], fill=bg, width=5)
            for z in umbrechen(d, p, fp, breite - 90):
                d.text((RAND + 80, y), z, font=fp, fill=fg); y += lh
            y += 40
        y -= 40
    elif typ == "cta":
        y = block(d, RAND, 200, f["titel"], "bold", 96, 56, breite, 380, fg, 1.1)
        y += 40
        d.rectangle([RAND, y, RAND + 140, y + 10], fill=akzent); y += 60
        if f.get("text"):
            y = block(d, RAND, y, f["text"], "med", 46, 32, breite, 360, sub, 1.32) + 40
        if f.get("preis"):
            fpz = font("bold", 36); pw = d.textlength(f["preis"], font=fpz)
            d.rounded_rectangle([RAND, y, RAND + pw + 60, y + 76], radius=38, fill=akzent)
            d.text((RAND + 30, y + 38), f["preis"], font=fpz, fill=NAVY, anchor="lm")
    else:
        y = y0 or 200
        if f.get("gross"):
            y = block(d, RAND, y, f["gross"], "bold", 200, 100, breite, 240, akzent, 1.0) + 30
        y = block(d, RAND, y, f["titel"], "bold", 80, 48, breite, 360, fg, 1.15)
        y += 36
        d.rectangle([RAND, y, RAND + 120, y + 8], fill=akzent); y += 56
        if f.get("text"):
            y = block(d, RAND, y, f["text"], "med", 48, 32, breite, unten - y, sub, 1.35)
    if typ in ("text", "liste") and y0 is None:
        # Inhalt vertikal mittig setzen (zweiter Durchgang)
        frei = (unten - 40) - y
        if frei > 60:
            return folie(spec, f, nr, total, y0=(y0 or (170 if typ == "liste" else 200)) + frei // 2)
    fuss(d, nr, total, fg, sub, akzent)
    return img


def render(spec, ordner):
    os.makedirs(ordner, exist_ok=True)
    folien = spec["folien"]
    pfade = []
    for i, f in enumerate(folien, 1):
        p = os.path.join(ordner, f"folie_{i:02d}.jpg")
        folie(spec, f, i, len(folien)).save(p, "JPEG", quality=92)
        pfade.append(p)
    return pfade


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    for p in render(spec, sys.argv[2]):
        print(p)
