"""Le Thermomètre BRVM (indice de santé du marché, propriété Campus Bourse) — visuel 1080x1350, thème clair.

Usage : python3 -I outils/thermometre.py <thermo.json> <sortie.png>
        python3 -I outils/thermometre.py --calcul <series.json> > thermo.json
series.json = {"date_txt": "...", "hausses": 17, "baisses": 13, "stables": 18,
               "series": {"<société>": [20 derniers cours OFFICIELS, du plus ancien au dernier], ...}}  (toutes les sociétés suivies)
thermo.json : date_txt, n (titres), score (0-100), above (% de titres au-dessus de leur moyenne du mois), n_above,
largeur (100 × hausses / (hausses + baisses) de la séance), hausses, baisses, stables, position (position moyenne des cours
dans leur fourchette plus bas – plus haut du mois, 0-100), nh / nl (titres à leur plus haut / plus bas du mois), hl (50 + 50 × (nh − nl) / n),
vol (moyenne des variations quotidiennes absolues du mois, en %).
MÉTHODE (fenêtre = 20 derniers cours, cours officiels) : score = moyenne de above, largeur, position, hl.
Zones : 0–35 FROID · 35–65 TIÈDE · 65–100 CHAUD. Un constat sur l'ampleur du mouvement, jamais une prévision.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge
from reel_une import F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG
BLEU = (46, 132, 170)
W, H = 1080, 1350
NB, NN = " ", " "
def fr(x, d=0): return f"{x:,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", NB)

def zone(s): return ("FROID", BLEU) if s < 35 else ("TIÈDE", OR) if s < 65 else ("CHAUD", ROUGE)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def couleur(v):  # 0 → bleu, 50 → or, 100 → rouge
    return mix(BLEU, OR, v / 50) if v < 50 else mix(OR, ROUGE, (v - 50) / 50)

def render(c, out):
    im = Image.new("RGB", (W, H), FOND)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((W - 480, -380, W + 380, 420), fill=(24, 78, 60, 30))
    im.paste(lay.filter(ImageFilter.GaussianBlur(50)), (0, 0), lay.filter(ImageFilter.GaussianBlur(50)))
    lg = badge(60); im.paste(lg, (50, 46), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W - 50, 76), "INDICE CAMPUS BOURSE", font=F(B, 22), fill=OR, anchor="rm")
    d.text((W // 2, 175), "Le Thermomètre BRVM", font=F(MB, 66), fill=FORET, anchor="mm")
    d.text((W // 2, 235), c["date_txt"] + " · " + str(c["n"]) + " sociétés cotées", font=F(M, 28), fill=GRIS, anchor="mm")
    # jauge
    cx, cy, R, ep = W // 2, 640, 300, 46
    for k in range(181):
        a0 = math.radians(180 + k); a1 = math.radians(180 + k + 1.2)
        col = couleur(k / 180 * 100)
        d.pieslice((cx - R, cy - R, cx + R, cy + R), 180 + k, 180 + k + 1.3, fill=col)
    d.ellipse((cx - R + ep, cy - R + ep, cx + R - ep, cy + R - ep), fill=FOND)
    d.rectangle((cx - R - 2, cy + 1, cx + R + 2, cy + 40), fill=FOND)
    for v, lab in ((0, "0"), (35, "35"), (65, "65"), (100, "100")):
        a = math.radians(180 + v * 1.8); x = cx + (R + 34) * math.cos(a); y = cy + (R + 34) * math.sin(a)
        d.text((x, y), lab, font=F(M, 22), fill=GRIS, anchor="mm")
    s = c["score"]; a = math.radians(180 + s * 1.8)
    tip = (cx + (R - ep - 20) * math.cos(a), cy + (R - ep - 20) * math.sin(a))
    perp = a + math.pi / 2; b1 = (cx + 14 * math.cos(perp), cy + 14 * math.sin(perp)); b2 = (cx - 14 * math.cos(perp), cy - 14 * math.sin(perp))
    d.polygon([tip, b1, b2], fill=FORET); d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=FORET)
    lab, col = zone(s)
    d.text((cx, cy + 90), f"{fr(s)}/100", font=F(MB, 96), fill=FORET, anchor="mm")
    d.rounded_rectangle((cx - 110, cy + 150, cx + 110, cy + 210), 30, fill=col)
    d.text((cx, cy + 180), lab, font=F(B, 36), fill=CARTE, anchor="mm")
    # 4 composantes
    items = [("Au-dessus de leur moyenne du mois", f"{c['n_above']} sur {c['n']}", c["above"]),
             ("Largeur de la séance", f"{c['hausses']} hausses · {c['baisses']} baisses", c["largeur"]),
             ("Position dans la fourchette du mois", f"{fr(c['position'])}{NN}% du chemin", c["position"]),
             ("Plus hauts / plus bas du mois", f"{c['nh']} au plus haut · {c['nl']} au plus bas", c["hl"])]
    y0 = 920
    for i, (t, v, sc) in enumerate(items):
        x = 50 + (i % 2) * 500; y = y0 + (i // 2) * 150
        d.rounded_rectangle((x, y, x + 480, y + 132), 24, fill=CARTE, outline=BORD, width=2)
        d.text((x + 26, y + 30), t, font=F(B, 22), fill=FORET, anchor="lm")
        d.text((x + 26, y + 70), v, font=F(M, 24), fill=GRIS, anchor="lm")
        d.rounded_rectangle((x + 26, y + 100, x + 454, y + 110), 5, fill=BORD)
        d.rounded_rectangle((x + 26, y + 100, x + 26 + int(428 * max(.02, min(1, sc / 100))), y + 110), 5, fill=couleur(sc))
    d.text((W // 2, 1232), f"Volatilité moyenne du mois : {fr(c['vol'], 1)}{NN}% par séance. Un constat, pas une prévision.",
           font=F(M, 21), fill=GRIS, anchor="mm")
    d.text((W // 2, 1282), TAG, font=F(B, 20), fill=FORET, anchor="mm")
    d.text((W // 2, 1314), "Pas un conseil en investissement.", font=F(M, 19), fill=GRIS, anchor="mm")
    im.save(out)

def calculer(x):
    S = {k: [float(v) for v in s[-20:]] for k, s in x["series"].items() if len(s) >= 15}
    n = len(S); above = pos = nh = nl = 0; vols = []
    for s in S.values():
        c, mm, hi, lo = s[-1], sum(s) / len(s), max(s), min(s)
        above += c > mm; pos += (c - lo) / (hi - lo) if hi > lo else .5; nh += c >= hi; nl += c <= lo
        vols.append(sum(abs(s[i] / s[i - 1] - 1) for i in range(1, len(s))) / (len(s) - 1) * 100)
    r = dict(date_txt=x["date_txt"], n=n, n_above=above, above=100 * above / n,
             largeur=100 * x["hausses"] / max(1, x["hausses"] + x["baisses"]), hausses=x["hausses"], baisses=x["baisses"],
             stables=x.get("stables", 0), position=100 * pos / n, nh=nh, nl=nl, hl=50 + 50 * (nh - nl) / n, vol=sum(vols) / n)
    r["score"] = (r["above"] + r["largeur"] + r["position"] + r["hl"]) / 4
    r["zone"] = zone(r["score"])[0]
    return r

if __name__ == "__main__":
    if sys.argv[1] == "--calcul":
        print(json.dumps(calculer(json.load(open(sys.argv[2], encoding="utf-8"))), ensure_ascii=False, indent=1))
    else:
        render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]); print("ok")
