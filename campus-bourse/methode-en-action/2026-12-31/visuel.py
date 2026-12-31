"""Visuel choc « La méthode en action » du 31/12/2026 : 48 sociétés, 10 passent, 3 à surveiller, 35 ne passent pas (1080x1350)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "outils"))
from PIL import Image, ImageDraw, ImageFilter
from reel_une import F, B, M, MB, OR, ROUGE, GRIS, FORET
from logo import negatif

W, H = 1080, 1350
BG, BG2 = (10, 20, 17), (18, 36, 30)
BLANC, PALE = (242, 238, 228), (160, 176, 168)
VERT, AMBRE, RGE = (62, 190, 130), (232, 170, 60), (214, 72, 59)
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
for y in range(H):
    t = y / H; d.line((0, y, W, y), fill=tuple(int(BG[i] * (1 - t) + BG2[i] * t) for i in range(3)))
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
g.ellipse((W - 500, -320, W + 300, 420), fill=(40, 120, 90, 60)); lay = lay.filter(ImageFilter.GaussianBlur(80)); im.paste(lay, (0, 0), lay)
d = ImageDraw.Draw(im)
lg = negatif(62, devise=False); im.paste(lg, (60, 52), lg)
d.text((W - 60, 84), "LA MÉTHODE EN ACTION", font=F(MB, 22), fill=OR, anchor="rm")
d.text((60, 165), "FIN DÉCEMBRE 2026 · 48 SOCIÉTÉS DE LA BRVM", font=F(MB, 26), fill=PALE, anchor="ls")
d.text((60, 280), "35 sur 48", font=F(B, 104), fill=RGE, anchor="ls")
d.text((60, 344), "ne passent pas notre vérification.", font=F(B, 46), fill=BLANC, anchor="ls")
d.text((60, 400), "Et 0 en décision d'achat.", font=F(B, 46), fill=OR, anchor="ls")
# grille de 48 points
cols, r, gap = 12, 30, 80; x0 = (W - (cols - 1) * gap) // 2; y0 = 482
coul = [VERT] * 10 + [AMBRE] * 3 + [RGE] * 35
for k, c in enumerate(coul):
    cx, cy = x0 + (k % cols) * gap, y0 + (k // cols) * gap
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c if c != RGE else (90, 40, 36), outline=c, width=4)
y = y0 + 4 * gap + 10
for c, n, t in [(VERT, "10", "passent la vérification"), (AMBRE, "3", "à surveiller"), (RGE, "35", "ne passent pas")]:
    d.ellipse((60, y - 14, 88, y + 14), fill=c); d.text((104, y), n, font=F(B, 38), fill=BLANC, anchor="lm")
    d.text((104 + d.textlength(n, font=F(B, 38)) + 16, y), t, font=F(M, 32), fill=BLANC, anchor="lm"); y += 56
y += 14
d.rounded_rectangle((60, y, W - 60, y + 150), 20, fill=(24, 44, 37), outline=(60, 90, 78), width=2)
d.text((88, y + 44), "Banques : 6 sur 17 passent · Industrie : 2 sur 8", font=F(MB, 28), fill=BLANC, anchor="ls")
d.text((88, y + 88), "Télécoms : 1 sur 3 · Agro-industrie : 1 sur 4", font=F(MB, 28), fill=BLANC, anchor="ls")
d.text((88, y + 130), "Distribution, consommation : 0", font=F(B, 28), fill=RGE, anchor="ls")
y += 186
d.text((W // 2, y), "Passer la vérification ne veut pas dire acheter.", font=F(B, 30), fill=OR, anchor="mm")
d.text((W // 2, H - 92), "Analyse Campus Bourse, fin décembre 2026 (méthode : campusbourse.com/methode).", font=F(M, 20), fill=PALE, anchor="mm")
d.text((W // 2, H - 60), "Résultat d'une méthode, pas une recommandation personnalisée. Pas un conseil en investissement.", font=F(M, 20), fill=PALE, anchor="mm")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visuel.png"); im.save(out); print(out, y)
