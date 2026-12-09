"""« La une du jour » Campus Bourse : 10 titres de la séance de la veille, en constats chiffrés (jamais de prévision).

Usage : python3 -I outils/une_du_jour.py <une.json> <dossier_sortie>
Produit une_fb.png (1080x1350, Facebook/LinkedIn) et une_tt.jpg (1080x1920, TikTok).

une.json = {
  "date_txt": "Séance du mardi 8 décembre 2026",
  "fenetre": "1 mois",                     # libellé de la fenêtre des séries (ex. 19 séances)
  "titres": [ {"nom": "Bernabé CI", "cours": 1880, "var": 6.82, "v1m": 8.99, "mm": 1756.3,
               "haut": 1895, "bas": 1645, "vol": 2.13, "serie": [..clôtures..]}, ... ]   # 10 max
}
Sélection (règle fixe, jamais « recommandée ») : les 10 plus fortes variations absolues de la séance.
Volatilité = moyenne des variations quotidiennes absolues sur la fenêtre : < 1,5 % calme, 1,5–2,5 % normale, > 2,5 % agitée.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge

def F(n, s):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, n)
        if os.path.exists(p): return ImageFont.truetype(p, s)
B, M, MB = "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Montserrat-Bold.ttf"
FOND, CARTE, BORD = (247, 243, 234), (255, 255, 255), (228, 221, 205)
FORET, OR, GRIS, VERT, ROUGE = (14, 42, 35), (196, 134, 28), (112, 122, 116), (31, 138, 91), (214, 72, 59)
TAG = "Campus Bourse | La référence de l'analyse fondamentale à la BRVM"

def fr(x, d=2, signe=False):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", " ")
    return (("+" if x > 0 else "−" if x < 0 else "") if signe else ("−" if x < 0 else "")) + s

def vol_lab(v): return ("Calme", VERT) if v < 1.5 else ("Normale", OR) if v <= 2.5 else ("Agitée", ROUGE)

def render(c, W, H, out):
    im = Image.new("RGB", (W, H), FOND); d = ImageDraw.Draw(im, "RGBA")
    tt = H > 1500; s = 1.0
    # bandeau
    bh = 250 if tt else 214
    d.rectangle((0, 0, W, bh), fill=FORET); d.rectangle((0, bh, W, bh + 8), fill=OR)
    lg = badge(74); im.paste(lg, (48, 40), lg)
    d.text((W - 48, 78), "BRVM", font=F(B, 30), fill=OR, anchor="rm")
    d.text((48, 150), "LA UNE DU JOUR", font=F(MB, 64 if tt else 58), fill=(246, 241, 228), anchor="lm")
    d.text((48, 202 if tt else 192), c["date_txt"] + " · les 10 plus fortes variations", font=F(M, 24), fill=(200, 210, 204), anchor="lm")
    # en-têtes de colonnes
    y = bh + (48 if tt else 36)
    cols = dict(nom=48, var=330, spark=496, pos=712, vol=W - 48)
    fh = F(B, 20)
    for k, t in (("nom", "TITRE · COURS"), ("var", "SÉANCE"), ("spark", c.get("fenetre", "1 MOIS").upper()), ("pos", "BAS · HAUT"), ("vol", "VOLATILITÉ")):
        d.text((cols[k] if k != "vol" else cols[k], y), t.replace("↔", "–"), font=fh, fill=GRIS, anchor="rm" if k == "vol" else "lm")
    y += 30
    n = len(c["titres"][:10]); pied = 170 if tt else 150
    rh = (H - y - pied) / n
    for i, t in enumerate(c["titres"][:10]):
        y0 = y + i * rh; cy = y0 + rh / 2; up = t["var"] >= 0; col = VERT if up else ROUGE
        d.rounded_rectangle((32, y0 + 6, W - 32, y0 + rh - 6), 18, fill=CARTE, outline=BORD)
        d.text((cols["nom"] + 8, cy - 16), t["nom"], font=F(B, 30 if tt else 27), fill=FORET, anchor="lm")
        d.text((cols["nom"] + 8, cy + 20), fr(t["cours"], 0) + " F", font=F(M, 24 if tt else 22), fill=GRIS, anchor="lm")
        # variation séance
        txt = fr(t["var"], 2, True) + "\u00a0%"; fv = F(B, 26 if tt else 24); tw = d.textlength(txt, font=fv)
        d.rounded_rectangle((cols["var"], cy - 22, cols["var"] + tw + 24, cy + 22), 22, fill=col + (34,))
        d.text((cols["var"] + 12, cy), txt, font=fv, fill=col, anchor="lm")
        # sparkline 1 mois
        sv = t["serie"]; lo, hi = min(sv), max(sv); hi = hi if hi > lo else lo + 1
        sx0, sx1, sy0, sy1 = cols["spark"], cols["spark"] + 100, cy - 22, cy + 22
        pts = [(sx0 + (sx1 - sx0) * k / (len(sv) - 1), sy1 - (v - lo) / (hi - lo) * (sy1 - sy0)) for k, v in enumerate(sv)]
        c1 = VERT if t["v1m"] >= 0 else ROUGE
        d.line(pts, fill=c1, width=4, joint="curve"); x, yy = pts[-1]; d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=c1)
        d.text((sx1 + 10, cy), fr(t["v1m"], 1, True) + "\u00a0%", font=F(B, 21), fill=c1, anchor="lm")
        # position bas-haut
        px0, px1 = cols["pos"], cols["pos"] + 140
        d.rounded_rectangle((px0, cy - 5, px1, cy + 5), 5, fill=BORD)
        p = 0.5 if t["haut"] == t["bas"] else (t["cours"] - t["bas"]) / (t["haut"] - t["bas"])
        mx = px0 + p * (px1 - px0); d.ellipse((mx - 11, cy - 11, mx + 11, cy + 11), fill=FORET, outline=OR, width=3)
        fs = F(M, 17)
        d.text((px0, cy + 24), fr(t["bas"], 0), font=fs, fill=GRIS, anchor="lm"); d.text((px1, cy + 24), fr(t["haut"], 0), font=fs, fill=GRIS, anchor="rm")
        # volatilité
        lab, lc = vol_lab(t["vol"])
        fl = F(B, 22); lw = d.textlength(lab, font=fl)
        d.ellipse((cols["vol"] - lw - 28, cy - 8, cols["vol"] - lw - 12, cy + 8), fill=lc)
        d.text((cols["vol"], cy), lab, font=fl, fill=FORET, anchor="rm")
    # pied
    yb = H - pied + 18
    d.text((W // 2, yb), "Constats calculés sur les cours de clôture. Ce ne sont pas des prévisions.", font=F(M, 20), fill=GRIS, anchor="mm")
    d.text((W // 2, yb + 34), "campusbourse.com", font=F(B, 30), fill=FORET, anchor="mm")
    d.text((W // 2, yb + 68), TAG, font=F(B, 19), fill=FORET, anchor="mm")
    d.text((W // 2, yb + 94), "Pas un conseil en investissement.", font=F(M, 18), fill=GRIS, anchor="mm")
    im.save(out, quality=92) if out.endswith(".jpg") else im.save(out)

if __name__ == "__main__":
    c = json.load(open(sys.argv[1], encoding="utf-8")); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
    render(c, 1080, 1350, os.path.join(o, "une_fb.png")); render(c, 1080, 1920, os.path.join(o, "une_tt.jpg")); print("ok")
