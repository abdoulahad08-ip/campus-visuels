"""Visuel « Bilan de séance BRVM » Campus Bourse (1080x1350, charte vert/or) — jours ouvrables 17h30.
Usage : python3 -I outils/bilan_seance.py <bilan.json> <sortie.png>
bilan.json = {
 "date_txt": "Mercredi 2 décembre 2026", "titre": "Sonatel porte la cote",
 "indice": {"niveau": 480.43, "var_pct": 2.49, "var_pts": 11.68, "serie": [ ... clôtures, la dernière = aujourd'hui ]},
 "hausses": 27, "stables": 8, "baisses": 13,
 "capitaux": "1,74 Md FCFA", "capitaux_note": "×0,9 la moyenne 20 séances" (optionnel),
 "contributions": [{"sym":"SNTS","nom":"Sonatel","pts":6.9}, ...] (optionnel, 3 à 4 lignes),
 "hausses_top": [{"sym":"SLBC","nom":"Solibra CI","var":7.50,"detail":"38 700 F · 22 MF échangés"}, x3],
 "baisses_top": [ idem x3 ],
 "focus": {"titre":"LES POIDS LOURDS DE LA COTE","note":"variation du jour","unite":" %","lignes":[{"sym","nom","val"}]} (optionnel, si pas de contributions),
 "lecture": "Le point d'attention : ... (≤ 220 caractères)",
 "solution": "Sur Campus Bourse : ... (≤ 120 caractères)"
}
Chiffres = UNIQUEMENT des données officielles vérifiées (brvm.org / classeur v8). Aucun statut, score ni prix sécurisé de société."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge
def F(n, s):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, n)
        if os.path.exists(p): return ImageFont.truetype(p, s)
B, M, MB = "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Montserrat-Bold.ttf"
NUIT, CARTE, BORD = (8, 26, 21), (15, 40, 32), (40, 74, 60)
OR, IV, GRIS = (232, 168, 62), (246, 241, 228), (170, 186, 178)
VERT, ROUGE, NEUTRE = (56, 196, 128), (240, 96, 84), (130, 146, 138)

def fr(x, d=2, signe=False):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", " ")
    return (("+" if x > 0 else "−" if x < 0 else "") if signe else ("−" if x < 0 else "")) + s

def wrap(d, t, f, mw):
    L, cur = [], ""
    for w in t.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > mw: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return L + [cur]

def tri(d, x, y, s, up, col):
    if up: d.polygon([(x, y + s), (x + s, y + s), (x + s / 2, y)], fill=col)
    else: d.polygon([(x, y), (x + s, y), (x + s / 2, y + s)], fill=col)

def carte(d, x0, y0, x1, y1): d.rounded_rectangle((x0, y0, x1, y1), 26, fill=CARTE, outline=BORD, width=2)

SOMBRE = (NUIT, CARTE, BORD, OR, IV, GRIS, VERT, ROUGE, NEUTRE)
CLAIR = ((247, 243, 234), (255, 255, 255), (228, 221, 205), (196, 134, 28), (14, 42, 35), (112, 122, 116), (31, 138, 91), (214, 72, 59), (160, 168, 162))

def render(c, out, g=16):
    global NUIT, CARTE, BORD, OR, IV, GRIS, VERT, ROUGE, NEUTRE
    NUIT, CARTE, BORD, OR, IV, GRIS, VERT, ROUGE, NEUTRE = CLAIR if c.get("theme") == "clair" else SOMBRE
    W, H = 1080, 1350; m = 54
    im = Image.new("RGB", (W, H), NUIT); d = ImageDraw.Draw(im, "RGBA")
    d.text((m, 50), "BILAN DE SÉANCE · BRVM", font=F(B, 22), fill=OR)
    d.text((m, 82), c["date_txt"], font=F(M, 30), fill=IV)
    lg = badge(74); im.paste(lg, (W - m - lg.width, 44), lg); d = ImageDraw.Draw(im, "RGBA")
    ft = F(MB, 58); y = 138
    for ln in wrap(d, c["titre"], ft, W - 2 * m)[:2]:
        d.text((m, y), ln, font=ft, fill=IV); y += 66
    # carte indice
    y0 = y + 12; y1 = y0 + 286; carte(d, m, y0, W - m, y1)
    i = c["indice"]; up = i["var_pct"] >= 0; col = VERT if up else ROUGE
    d.text((m + 30, y0 + 26), "BRVM COMPOSITE", font=F(B, 21), fill=GRIS)
    d.text((m + 26, y0 + 50), fr(i["niveau"]), font=F(MB, 92), fill=IV)
    tri(d, m + 30, y0 + 170, 22, up, col)
    d.text((m + 62, y0 + 160), f"{fr(i['var_pct'], 2, True)} %  ·  {fr(i['var_pts'], 2, True)} pts", font=F(B, 32), fill=col)
    s = i.get("serie", [])
    if len(s) >= 2:
        sx0, sx1, sy0, sy1 = 600, W - m - 30, y0 + 34, y0 + 140
        lo, hi = min(s), max(s); hi = hi if hi > lo else lo + 1
        pts = [(sx0 + (sx1 - sx0) * k / (len(s) - 1), sy1 - (v - lo) / (hi - lo) * (sy1 - sy0)) for k, v in enumerate(s)]
        d.line(pts, fill=IV, width=4, joint="curve"); x, yy = pts[-1]; d.ellipse((x - 9, yy - 9, x + 9, yy + 9), fill=col)
        d.text((sx1, sy1 + 14), f"{len(s)} dernières séances", font=F(M, 18), fill=GRIS, anchor="ra")
    # breadth
    by = y0 + 214; bx0, bx1 = m + 30, 700
    tot = c["hausses"] + c["stables"] + c["baisses"]; x = bx0
    for n, cc in ((c["hausses"], VERT), (c["stables"], NEUTRE), (c["baisses"], ROUGE)):
        w = (bx1 - bx0) * n / tot
        if w > 0: d.rounded_rectangle((x, by, x + w - 4, by + 16), 8, fill=cc); x += w
    fb = F(B, 21)
    tri(d, bx0, by + 34, 14, True, VERT); d.text((bx0 + 22, by + 28), f"{c['hausses']} hausses", font=fb, fill=VERT)
    d.text(((bx0 + bx1) / 2, by + 28), f"{c['stables']} stables", font=fb, fill=GRIS, anchor="ma")
    tw = d.textlength(f"{c['baisses']} baisses", font=fb); tri(d, bx1 - tw - 22, by + 34, 14, False, ROUGE)
    d.text((bx1, by + 28), f"{c['baisses']} baisses", font=fb, fill=ROUGE, anchor="ra")
    d.line((730, by - 8, 730, by + 60), fill=BORD, width=2)
    d.text((752, by - 12), "CAPITAUX ÉCHANGÉS", font=F(B, 17), fill=GRIS)
    d.text((752, by + 10), c["capitaux"], font=F(MB, 30), fill=IV)
    if c.get("capitaux_note"): d.text((752, by + 48), c["capitaux_note"], font=F(M, 16), fill=GRIS)
    y = y1 + g
    # contributions
    if not c.get("contributions") and c.get("focus"):
        f_ = c["focus"]; c = dict(c, contributions=[{"sym": r["sym"], "nom": r["nom"], "pts": r["val"]} for r in f_["lignes"]],
                               _titre=f_["titre"], _note=f_.get("note", ""), _unite=f_.get("unite", ""), _dec=2)
    if c.get("contributions"):
        ct = c["contributions"][:4]; h = 62 + 40 * len(ct); carte(d, m, y, W - m, y + h)
        d.text((m + 30, y + 24), c.get("_titre", "QUI A FAIT BOUGER L'INDICE ?"), font=F(B, 21), fill=GRIS)
        d.text((W - m - 30, y + 26), c.get("_note", "contribution estimée, en points"), font=F(M, 17), fill=GRIS, anchor="ra")
        mx = max(abs(r["pts"]) for r in ct) or 1; yy = y + 62
        for r in ct:
            d.text((m + 30, yy), r["sym"], font=F(B, 24), fill=IV); d.text((m + 170, yy + 2), r["nom"], font=F(M, 22), fill=GRIS)
            bw = 220 * abs(r["pts"]) / mx; cc = VERT if r["pts"] >= 0 else ROUGE
            d.rounded_rectangle((640, yy + 6, 640 + bw, yy + 28), 6, fill=cc)
            d.text((W - m - 30, yy), fr(r["pts"], c.get("_dec", 1), True) + c.get("_unite", ""), font=F(B, 24), fill=cc, anchor="ra"); yy += 40
        y += h + g
    # hausses / baisses
    cw = (W - 2 * m - 22) // 2; h = 58 + 3 * 72
    for k, (cle, lab, cc) in enumerate((("hausses_top", "PLUS FORTES HAUSSES", VERT), ("baisses_top", "PLUS FORTES BAISSES", ROUGE))):
        x0 = m + k * (cw + 22); carte(d, x0, y, x0 + cw, y + h)
        tri(d, x0 + 24, y + 26, 14, k == 0, cc); d.text((x0 + 46, y + 20), lab, font=F(B, 20), fill=cc); yy = y + 56
        for r in c[cle][:3]:
            d.text((x0 + 24, yy), r["sym"], font=F(B, 26), fill=IV)
            d.text((x0 + 24 + d.textlength(r["sym"] + " ", font=F(B, 26)), yy + 5), r["nom"], font=F(M, 18), fill=GRIS)
            d.text((x0 + cw - 24, yy), f"{fr(r['var'], 2, True)} %", font=F(B, 28), fill=cc, anchor="ra")
            if r.get("detail"): d.text((x0 + 24, yy + 34), r["detail"], font=F(M, 17), fill=GRIS)
            yy += 72
    y += h + g
    # lecture + solution
    fl, fs = F(M, 24), F(B, 22)
    L = wrap(d, c["lecture"], fl, W - 2 * m - 60)[:3]; S = wrap(d, c["solution"], fs, W - 2 * m - 60)[:2]
    h = 58 + 33 * len(L) + 12 + 30 * len(S) + 16
    d.rounded_rectangle((m, y, W - m, y + h), 26, fill=(232, 168, 62, 26), outline=OR, width=2)
    d.text((m + 30, y + 20), "LA LECTURE CAMPUS BOURSE", font=F(B, 20), fill=OR); yy = y + 54
    for ln in L: d.text((m + 30, yy), ln, font=fl, fill=IV); yy += 33
    yy += 12
    for ln in S: d.text((m + 30, yy), ln, font=fs, fill=OR); yy += 30
    fin = y + h
    if y + h > H - 88: print("ATTENTION : contenu trop long, raccourcis la lecture ou la solution", file=sys.stderr)
    # pied
    d.text((m, H - 66), "Campus Bourse | La référence de l'analyse fondamentale à la BRVM", font=F(B, 18), fill=IV)
    d.text((m, H - 40), "Information et éducation financière. Pas un conseil en investissement.", font=F(M, 15), fill=GRIS)
    d.text((W - m, H - 52), "campusbourse.com", font=F(B, 22), fill=IV, anchor="ra")
    im.save(out, optimize=True)
    return fin

if __name__ == "__main__":
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    fin = render(c, sys.argv[2])
    reste = 1350 - 104 - fin
    if reste > 30:  # répartit l'espace libre entre les blocs
        n = 3 if (c.get("contributions") or c.get("focus")) else 2
        render(c, sys.argv[2], 16 + reste // n)
    print("ok")
