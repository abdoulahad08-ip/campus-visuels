"""Affiche « La question dividende » (1080x1350, Facebook / LinkedIn), charte Campus Bourse claire, logo officiel.
Usage : python3 -I outils/affiche_dividende.py affiche.json sortie.png
affiche.json = {
 "surtitre": "SONATEL ▸ DIVIDENDE 2027 ?", "symbole": "SNTS",
 "titre": ["Ligne 1", "Ligne 2 (dont le mot entre * * est en or)"],
 "accroche": "la perte évitable, 1 ligne (TON.md : aversion à la perte)",
 "chiffres": [{"label":"…","sous":"…","valeur":341.96,"unite":"Mds","fmt":1,"couleur":"vert|or|rouge"}]   (3 à 4 lignes, barres proportionnelles),
 "historique": {"titre":"Dividende net par action (FCFA)","annees":[2021,...],"valeurs":[...]},   (facultatif)
 "retenir": ["3 puces factuelles, **gras** possible"],
 "question": "Ton estimation ?", "choix": ["< 180 F", "180-190 F", "> 190 F"],
 "destination": "1 ligne : ce que l'abonné voit sur Campus Bourse",
 "source": "Source : …"
}
Jamais d'estimation de Campus Bourse (c'est le public qui devine) ; aucune décision, score ou prix sécurisé ; aucun site tiers cité."""
import json, os, sys, re
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import F, B, M, MB, OR, VERT, ROUGE, GRIS, FORET, TAG, wrap
from logo import badge
W, H = 1080, 1350
FOND, CARTE, BORD = (247, 243, 234), (255, 255, 255), (228, 221, 205)
OR_PALE = (250, 238, 210)
COUL = {"vert": (24, 78, 60), "or": OR, "rouge": ROUGE}
NB = "\u202f"

def fr(x, d):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", NB)
    return ("−" if x < 0 else "") + s

def riche(d, x, y, txt, f, fb, col, colb=None, anchor="ls"):
    """Texte avec **gras**."""
    colb = colb or col
    for k, part in enumerate(re.split(r"\*\*", txt)):
        ff, cc = (fb, colb) if k % 2 else (f, col)
        d.text((x, y), part, font=ff, fill=cc, anchor=anchor); x += d.textlength(part, font=ff)

def main(src, out):
    c = json.load(open(src, encoding="utf-8"))
    im = Image.new("RGB", (W, H), FOND)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.ellipse((W - 420, -300, W + 300, 380), fill=(24, 78, 60, 30)); g.ellipse((-300, H - 360, 360, H + 240), fill=OR + (34,))
    lay = lay.filter(ImageFilter.GaussianBlur(70)); im.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(im)
    # en-tête
    lg = badge(78, "h"); im.paste(lg, (56, 44), lg)
    d.rounded_rectangle((W - 260, 56, W - 56, 110), 12, fill=FORET)
    d.text((W - 158, 83), "BRVM · " + c["symbole"], font=F(MB, 24), fill=OR, anchor="mm")
    d.line((56, 148, W - 56, 148), fill=OR, width=2)
    d.text((56, 190), c["surtitre"], font=F(MB, 26), fill=GRIS, anchor="ls")
    y = 250
    for l in c["titre"]:
        x = 56
        for k, part in enumerate(re.split(r"\*", l)):
            col = OR if k % 2 else FORET; ft = F(B, 58)
            d.text((x, y), part, font=ft, fill=col, anchor="ls"); x += d.textlength(part, font=ft)
        y += 68
    # accroche (perte)
    y -= 34; fa = F(M, 30); La = wrap(d, c["accroche"], fa, W - 150)
    d.rounded_rectangle((56, y - 6, 64, y - 6 + len(La) * 40 + 4), 3, fill=ROUGE)
    for l in La: d.text((84, y + 26), l, font=fa, fill=FORET, anchor="ls"); y += 40
    # carte chiffres
    y += 20; ch = c["chiffres"]; hist = c.get("historique")
    hc = 88 + 80 * len(ch) + (146 if hist else 0)
    d.rounded_rectangle((56, y, W - 56, y + hc), 26, fill=CARTE, outline=BORD, width=2)
    d.text((88, y + 52), "Les chiffres à avoir en tête", font=F(B, 34), fill=FORET, anchor="ls")
    vmax = max(abs(e["valeur"]) for e in ch if e.get("barre", True)) or 1
    yy = y + 86
    for e in ch:
        d.line((88, yy - 6, W - 88, yy - 6), fill=BORD, width=1)
        d.text((88, yy + 30), e["label"], font=F(B, 28), fill=FORET, anchor="ls")
        if e.get("sous"): d.text((88, yy + 58), e["sous"], font=F(M, 21), fill=GRIS, anchor="ls")
        col = COUL[e.get("couleur", "vert")]
        if e.get("barre", True):
            bx = 470; bw = int(260 * abs(e["valeur"]) / vmax)
            d.rounded_rectangle((bx, yy + 14, bx + max(10, bw), yy + 48), 8, fill=col)
        val = fr(e["valeur"], e.get("fmt", 1)); fv = F(MB, 40)
        d.text((W - 160, yy + 46), val, font=fv, fill=col, anchor="rs")
        d.text((W - 150, yy + 46), e.get("unite", ""), font=F(MB, 22), fill=col, anchor="ls")
        yy += 80
    if hist:
        d.line((88, yy - 6, W - 88, yy - 6), fill=BORD, width=1)
        d.text((88, yy + 30), hist["titre"], font=F(B, 24), fill=FORET, anchor="ls")
        n = len(hist["valeurs"]); vm = max(hist["valeurs"]); bw = 120; gap = (W - 176 - n * bw) / (n - 1)
        for k, (a, v) in enumerate(zip(hist["annees"], hist["valeurs"])):
            x0 = 88 + k * (bw + gap); hh = int(40 * v / vm); base = yy + 112
            d.rounded_rectangle((x0, base - hh, x0 + bw, base), 6, fill=OR if k == n - 1 else (226, 196, 140))
            d.text((x0 + bw / 2, base - hh - 8), fr(v, 1 if v % 1 else 0), font=F(MB, 21), fill=FORET, anchor="ms")
            d.text((x0 + bw / 2, base + 24), str(a), font=F(M, 19), fill=GRIS, anchor="ms")
        yy += 146
    y += hc + 18
    # à retenir
    R = c["retenir"]; hr = 64 + 42 * len(R)
    d.rounded_rectangle((56, y, W - 56, y + hr), 22, fill=OR_PALE)
    d.rectangle((56, y + 14, 63, y + hr - 14), fill=OR)
    d.text((88, y + 42), "À  RETENIR", font=F(MB, 24), fill=OR, anchor="ls")
    for k, t in enumerate(R):
        yb = y + 86 + 42 * k
        d.rectangle((90, yb - 18, 102, yb - 6), fill=OR)
        riche(d, 118, yb, t, F(M, 25), F(B, 25), FORET)
    y += hr + 18
    # question / sondage
    d.rounded_rectangle((56, y, W - 56, y + 104), 22, fill=FORET)
    d.text((88, y + 46), c["question"], font=F(B, 32), fill=(255, 255, 255), anchor="ls")
    d.text((88, y + 84), "Réponds en commentaire 👇".replace(" 👇", ""), font=F(B, 26), fill=OR, anchor="ls")
    x = W - 80
    for t in reversed(c["choix"]):
        fb = F(MB, 24); tw = d.textlength(t, font=fb) + 34
        d.rounded_rectangle((x - tw, y + 28, x, y + 76), 10, fill=(255, 255, 255))
        d.text((x - tw / 2, y + 52), t, font=fb, fill=FORET, anchor="mm"); x -= tw + 14
    y += 104 + 22
    # destination + pied
    d.text((W // 2, y + 8), c["destination"], font=F(B, 26), fill=FORET, anchor="mm")
    d.text((W // 2, y + 46), "campusbourse.com", font=F(MB, 28), fill=OR, anchor="mm")
    d.text((W // 2, H - 72), c["source"], font=F(M, 19), fill=GRIS, anchor="mm")
    d.text((W // 2, H - 42), TAG + " · Pas un conseil en investissement.", font=F(M, 19), fill=GRIS, anchor="mm")
    im.save(out, quality=95); print("ok", out, "bas du contenu :", y + 46)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
