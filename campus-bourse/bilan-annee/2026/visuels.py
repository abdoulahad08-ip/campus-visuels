"""Bilan de l'année 2026 : carrousel de 3 images 1080x1350 (couverture, indices, 48 titres)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "outils"))
from PIL import Image, ImageDraw, ImageFilter
from reel_une import F, B, M, MB, OR
from logo import negatif

W, H = 1080, 1350
BG, BG2 = (10, 20, 17), (18, 36, 30)
BLANC, PALE, LIGNE = (242, 238, 228), (150, 168, 160), (40, 62, 54)
VERT, RGE, OR2 = (62, 190, 130), (224, 88, 72), (232, 170, 60)
d0 = json.load(open(os.path.join(HERE, "donnees.json"), encoding="utf-8"))
NB = "\u202f"
def pc(x, d=1): return ("+" if x > 0 else "−" if x < 0 else "") + f"{abs(x):.{d}f}".replace(".", ",") + NB + "%"

def fond(n, total=3):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line((0, y, W, y), fill=tuple(int(BG[i] * (1 - t) + BG2[i] * t) for i in range(3)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.ellipse((W - 520, -340, W + 320, 420), fill=(40, 120, 90, 60)); g.ellipse((-360, H - 420, 360, H + 300), fill=OR + (36,))
    lay = lay.filter(ImageFilter.GaussianBlur(80)); im.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(im); lg = negatif(56, devise=False); im.paste(lg, (60, 50), lg)
    d.text((W - 60, 78), f"BILAN 2026 · {n}/{total}", font=F(MB, 22), fill=OR, anchor="rm")
    return im, d

def pied(d, src):
    d.text((W // 2, H - 84), src, font=F(M, 17), fill=PALE, anchor="mm")
    d.text((W // 2, H - 54), "Performance passée non garantie. Information de marché, pas un conseil en investissement.", font=F(M, 17), fill=PALE, anchor="mm")

SRC = "Source : BRVM, séances du 31/12/2025 au 31/12/2026 ; calculs Campus Bourse (cours, dividendes non inclus)."

# ---------- 1. couverture : la dispersion ----------
im, d = fond(1)
d.text((60, 170), "LA BRVM EN 2026", font=F(MB, 28), fill=PALE, anchor="ls")
d.text((60, 300), pc(d0["composite_var"]), font=F(B, 150), fill=VERT, anchor="ls")
d.text((60, 360), "pour le BRVM Composite, à " + f"{d0['composite']:.2f}".replace(".", ",") + " points.", font=F(MB, 34), fill=BLANC, anchor="ls")
d.text((60, 452), "Mais derrière la moyenne :", font=F(B, 50), fill=BLANC, anchor="ls")
d.text((60, 514), "de +172 % à −35 %.", font=F(B, 50), fill=OR2, anchor="ls")
# nuage de points : les 48 titres sur un axe
ax0, ax1, ya = 90, W - 90, 760
vmin, vmax = -40, 180
X = lambda v: ax0 + (v - vmin) / (vmax - vmin) * (ax1 - ax0)
d.line((ax0, ya, ax1, ya), fill=LIGNE, width=3)
for t in (-25, 0, 50, 100, 150):
    d.line((X(t), ya - 8, X(t), ya + 8), fill=PALE if t == 0 else LIGNE, width=2)
    d.text((X(t), ya + 40), pc(t, 0) if t else "0" + NB + "%", font=F(M, 20), fill=PALE, anchor="mm")
from collections import defaultdict
pile = defaultdict(int)
for nom, v in sorted(d0["titres"], key=lambda x: x[1]):
    b = round(X(v) / 26); k = pile[b]; pile[b] += 1
    cy = ya - 26 - k * 26; cx = X(v)
    c = VERT if v > 0 else RGE
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=c)
hi = d0["titres"][0]; lo = d0["titres"][-1]
d.text((X(hi[1]), ya + 90), f"{hi[0]}", font=F(B, 24), fill=VERT, anchor="mm"); d.text((X(hi[1]), ya + 120), pc(hi[1]), font=F(B, 28), fill=VERT, anchor="mm")
d.text((X(lo[1]) + 40, ya + 90), f"{lo[0]}", font=F(B, 24), fill=RGE, anchor="mm"); d.text((X(lo[1]) + 40, ya + 120), pc(lo[1]), font=F(B, 28), fill=RGE, anchor="mm")
d.text((W // 2, ya + 190), "Chaque point = un des 48 titres de la cote", font=F(M, 22), fill=PALE, anchor="mm")
y = ya + 260
for c, t in [(VERT, "39 titres en hausse · 5 ont plus que doublé"), (RGE, "9 titres en baisse"), (OR2, "0 titre en décision d'achat au 31 décembre")]:
    d.ellipse((60, y - 12, 84, y + 12), fill=c); d.text((104, y), t, font=F(MB, 30), fill=BLANC, anchor="lm"); y += 52
pied(d, SRC); im.save(os.path.join(HERE, "bilan_1.png"))

# ---------- 2. les indices ----------
im, d = fond(2)
d.text((60, 170), "LES 12 INDICES EN 2026", font=F(MB, 28), fill=PALE, anchor="ls")
d.text((60, 250), "La plus forte hausse", font=F(B, 52), fill=BLANC, anchor="ls")
d.text((60, 312), "n'est pas la mieux notée.", font=F(B, 52), fill=OR2, anchor="ls")
y = 400; vm = 75; bx = 440; bw = 300
for nom, v, et in d0["indices"]:
    hi = nom in ("Services Publics",) or et == 5
    d.text((60, y + 22), nom, font=F(B if hi else MB, 26), fill=BLANC, anchor="lm")
    c = RGE if v < 0 else (VERT if nom not in ("BRVM Composite", "Composite Total Return") else (120, 150, 140))
    w = int(bw * abs(v) / vm)
    if v >= 0: d.rounded_rectangle((bx, y + 8, bx + w, y + 36), 6, fill=c)
    else: d.rounded_rectangle((bx, y + 8, bx + max(w, 8), y + 36), 6, fill=c)
    d.text((bx + max(w, 8) + 12, y + 22), pc(v), font=F(B, 24), fill=c, anchor="lm")
    if et:
        sx = W - 60 - 5 * 24
        for k in range(5):
            import math
            cx0, cy0 = sx + k * 24 + 10, y + 22
            pts = [(cx0 + (10 if j % 2 == 0 else 4.2) * math.sin(j * math.pi / 5), cy0 - (10 if j % 2 == 0 else 4.2) * math.cos(j * math.pi / 5)) for j in range(10)]
            d.polygon(pts, fill=OR2 if k < et else LIGNE)
    y += 58
d.text((W - 60, 380), "Note Campus Bourse", font=F(M, 18), fill=PALE, anchor="rm")
y += 20
d.rounded_rectangle((60, y, W - 60, y + 120), 18, fill=(24, 44, 37), outline=LIGNE, width=2)
d.text((88, y + 46), "Services Publics : +72,8 %, mais 1 étoile sur 5.", font=F(B, 27), fill=BLANC, anchor="ls")
d.text((88, y + 90), "Une forte hausse ne dit pas si la valeur est de qualité.", font=F(M, 25), fill=OR2, anchor="ls")
pied(d, "Source : BRVM, indices du 31/12/2025 au 31/12/2026 ; étoiles : notation Campus Bourse au 31/12/2026."); im.save(os.path.join(HERE, "bilan_2.png"))

# ---------- 3. les 48 titres ----------
im, d = fond(3)
d.text((60, 170), "LES 48 TITRES EN 2026", font=F(MB, 28), fill=PALE, anchor="ls")
d.text((60, 240), "De +172,4 % à −34,8 %.", font=F(B, 50), fill=BLANC, anchor="ls")
T = d0["titres"]; col = [T[:24], T[24:]]; y0 = 300; rh = 37; cw = 470
for ci, lst in enumerate(col):
    x = 60 + ci * (cw + 20)
    for k, (nom, v) in enumerate(lst):
        y = y0 + k * rh; rang = ci * 24 + k + 1
        if k % 2 == 0: d.rounded_rectangle((x - 6, y, x + cw, y + rh - 3), 6, fill=(20, 38, 32))
        c = VERT if v > 0 else RGE if v < 0 else PALE
        d.text((x + 26, y + rh / 2), str(rang), font=F(M, 18), fill=PALE, anchor="rm")
        d.text((x + 40, y + rh / 2), nom, font=F(MB, 19), fill=BLANC, anchor="lm")
        w = int(70 * min(abs(v), 180) / 180)
        bx = x + cw - 168
        d.rounded_rectangle((bx, y + 12, bx + max(w, 4), y + rh - 15), 4, fill=c)
        d.text((x + cw - 8, y + rh / 2), pc(v), font=F(B, 20), fill=c, anchor="rm")
pied(d, SRC); im.save(os.path.join(HERE, "bilan_3.png"))
print("ok")
