"""Fiche société Campus Bourse (1080x1350) — une société par semaine, données du classeur v8 ('Données historiques' + 'Portefeuille Titres').
Usage : python3 -I outils/fiche_societe.py <fiche.json> <sortie.png>
fiche.json = {
 "symbole":"SDSC","secteur":"Industriels","nom":"AGL Côte d'Ivoire",
 "description":"1 à 2 lignes factuelles et vérifiées (activité, actionnaire, flottant)",
 "date_cours":"04/12/2026","cours":2450,"nb_actions":54435300,
 "annees":[2021,...,2025],"ca":[Md...],"rn":[Md...],"bnpa":[...],"dividende":[F...],"roe":[%...],"capitaux_propres":[Md...],
 "libelle_ca":"(facultatif) « Produit net bancaire » pour les banques ; défaut « Chiffre d'affaires »",
 "per_sur_bnpa":true (facultatif : PER = cours ÷ BNPA, comme dans le Reel, quand nb_actions = seules actions cotées à la BRVM),
 "libelle_cap":"(facultatif) titre de la case capitalisation",
 "lecture":"≤ 230 caractères, pédagogique, sans conseil",
 "a_retenir":["3 puces factuelles ≤ 60 caractères"]
}
Interdit : statut, score, note, badge, prix sécurisé, valeur intrinsèque, projection. Aucune source affichée."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge
def F(n, s):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, n)
        if os.path.exists(p): return ImageFont.truetype(p, s)
B, M, MB = "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Montserrat-Bold.ttf"
# Thème clair (7 déc 2026) : fond ivoire, cartes blanches, texte vert forêt, accents or
NUIT, CARTE, BORD = (247, 243, 234), (255, 255, 255), (228, 221, 205)
OR, IV, GRIS, VERT, ROUGE = (196, 134, 28), (14, 42, 35), (112, 122, 116), (31, 138, 91), (214, 72, 59)
BARRE_CA, FORET = (24, 78, 60), (14, 42, 35)
TAG = "Campus Bourse | La référence de l'analyse fondamentale à la BRVM"

def fr(x, d=1, signe=False):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", " ")
    if signe: return ("+" if x > 0 else "−" if x < 0 else "") + s
    return ("−" if x < 0 else "") + s

def wrap(d, t, f, mw):
    L, cur = [], ""
    for w in t.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > mw: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return L + [cur]

def carte(d, x0, y0, x1, y1):
    d.rounded_rectangle((x0 + 2, y0 + 5, x1 + 2, y1 + 6), 24, fill=(14, 42, 35, 14))
    d.rounded_rectangle((x0, y0, x1, y1), 24, fill=CARTE, outline=BORD, width=2)

def render(c, out):
    W, H, m = 1080, 1350, 50
    im = Image.new("RGB", (W, H), NUIT); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, 12), fill=FORET); d.rectangle((0, 12, W, 16), fill=OR)
    # en-tête
    tag = f"FICHE SOCIÉTÉ · BRVM · {c['symbole']}"
    tw = d.textlength(tag, font=F(B, 20)); d.rounded_rectangle((m, 40, m + tw + 28, 76), 10, fill=FORET)
    d.text((m + 14, 58), tag, font=F(B, 20), fill=(247, 243, 234), anchor="lm")
    d.text((m + tw + 44, 58), c["secteur"].upper(), font=F(B, 20), fill=GRIS, anchor="lm")
    lg = badge(80); im.paste(lg, (W - m - lg.width, 30), lg); d = ImageDraw.Draw(im, "RGBA")
    fn = 70
    while d.textlength(c["nom"], font=F(MB, fn)) > W - 2 * m: fn -= 2
    d.text((m, 92), c["nom"], font=F(MB, fn), fill=IV)
    y = 92 + fn + 14
    for ln in wrap(d, c["description"], F(M, 22), W - 2 * m)[:2]:
        d.text((m, y), ln, font=F(M, 22), fill=GRIS); y += 31
    y += 12
    # indicateurs
    cap = c["cours"] * c["nb_actions"] / 1e9
    rn, div, cp = c["rn"][-1], c["dividende"][-1], c["capitaux_propres"][-1]
    per = cap / rn if rn > 0 else None
    per_prec = cap / c["rn"][-2] if c["rn"][-2] > 0 else None
    if c.get("per_sur_bnpa"):   # nb d'actions cotées à la BRVM ≠ nb total d'actions (ex. ETI, triple cotation)
        per, per_prec = (c["cours"] / b if b > 0 else None for b in (c["bnpa"][-1], c["bnpa"][-2]))
    if per is None: per_prec = None   # dernier exercice en perte : pas de PER flatteur d'une autre année (31/12/2026)
    tiles = [(f"COURS AU {c['date_cours']}", fr(c["cours"], 0), "FCFA", IV),
             (c.get("libelle_cap", "CAPITALISATION"), fr(cap, 1), "Md FCFA", IV),
             (f"PER (RN {c['annees'][-1]})", (fr(per, 1) + "x") if per else "n.s.", f"{fr(per_prec,1)}x sur RN {c['annees'][-2]}" if per_prec else "", ROUGE if per and per > 25 else IV),
             ("RENDEMENT DIVIDENDE", fr(div / c["cours"] * 100, 1) + " %", f"{fr(div, 2 if 0 < div < 10 else 0)} F / action", IV)]
    tw_ = (W - 2 * m - 3 * 14) / 4; th = 128
    for i, (lab, val, sub, col) in enumerate(tiles):
        x0 = m + i * (tw_ + 14); carte(d, x0, y, x0 + tw_, y + th)
        d.text((x0 + 18, y + 18), lab, font=F(B, 14), fill=GRIS)
        fv = 40
        while d.textlength(val, font=F(MB, fv)) > tw_ - 30: fv -= 2
        d.text((x0 + 18, y + 42), val, font=F(MB, fv), fill=col)
        if sub: d.text((x0 + 18, y + 96), sub, font=F(M, 15), fill=GRIS)
    y += th + 18
    # graphique CA / RN
    h = 400; carte(d, m, y, W - m, y + h)
    lca = c.get("libelle_ca", "Chiffre d'affaires"); aca = "PNB" if lca.lower().startswith("produit net") else "CA"
    tit = f"{lca.upper()} ET RÉSULTAT NET"
    d.text((m + 26, y + 22), tit, font=F(B, 20), fill=IV)
    d.text((m + 26 + d.textlength(tit + "  ", font=F(B, 20)), y + 24), "Md FCFA", font=F(M, 18), fill=GRIS)
    a0, a1 = c["annees"][0], c["annees"][-1]
    vca = (c["ca"][-1] / c["ca"][0] - 1) * 100; vrn = (c["rn"][-1] / c["rn"][0] - 1) * 100
    d.text((m + 26, y + 56), fr(vca, 1, True) + " %", font=F(MB, 30), fill=VERT if vca >= 0 else ROUGE)
    d.text((m + 26 + d.textlength(fr(vca, 1, True) + " %  ", font=F(MB, 30)), y + 66), f"{aca} {a0}-{a1}", font=F(M, 17), fill=GRIS)
    x2 = m + 380
    if c["rn"][0] > 0 and c["rn"][-1] > 0:
        trn, lrn, crn = fr(vrn, 1, True) + " %", f"Résultat net {a0}-{a1}", VERT if vrn >= 0 else ROUGE
    else:   # une perte en début ou en fin : une variation en % n'a pas de sens -> cumul (31/12/2026)
        cum = sum(c["rn"]); trn, lrn, crn = fr(cum, 1, True) + " Md", f"Résultat net cumulé {a0}-{a1}", VERT if cum >= 0 else ROUGE
    d.text((x2, y + 56), trn, font=F(MB, 30), fill=crn)
    d.text((x2 + d.textlength(trn + "  ", font=F(MB, 30)), y + 66), lrn, font=F(M, 17), fill=GRIS)
    # légende
    lx = W - m - 26
    for lab, col in (("Résultat net", OR), (lca, BARRE_CA)):
        tl = d.textlength(lab, font=F(M, 16)); d.text((lx, y + 26), lab, font=F(M, 16), fill=GRIS, anchor="ra")
        d.rectangle((lx - tl - 22, y + 30, lx - tl - 8, y + 44), fill=col); lx -= tl + 44
    gx0, gx1, gy0, gy1 = m + 40, W - m - 30, y + 120, y + h - 50
    mx = max(c["ca"]) * 1.12; n = len(c["annees"]); slot = (gx1 - gx0) / n; bw = slot * 0.3
    for q in (0.25, 0.5, 0.75):
        yq = gy1 - (gy1 - gy0) * q; d.line((gx0, yq, gx1, yq), fill=(238, 233, 222), width=1)
    d.line((gx0, gy1, gx1, gy1), fill=BORD, width=2)
    for i, an in enumerate(c["annees"]):
        cx = gx0 + slot * (i + .5)
        for k, (v, col) in enumerate(((c["ca"][i], BARRE_CA), (c["rn"][i], OR))):
            bx = cx - bw - 3 + k * (bw + 6); top = gy1 - (gy1 - gy0) * max(v, 0) / mx
            d.rounded_rectangle((bx, top, bx + bw, gy1), 6 if gy1 - top > 12 else 0, fill=col)
            d.text((bx + bw / 2, top - 6), fr(v, 1), font=F(B, 16), fill=FORET if k == 0 else OR, anchor="ms")
        d.text((cx, gy1 + 14), str(an), font=F(B, 18), fill=GRIS, anchor="ma")
    y += h + 18
    # deux mini-panneaux : dividende vs BNPA ; ROE
    pw = (W - 2 * m - 18) / 2; ph = 270
    for k in range(2):
        x0 = m + k * (pw + 18); carte(d, x0, y, x0 + pw, y + ph)
        if k == 0:
            d.text((x0 + 22, y + 20), "DIVIDENDE ET BÉNÉFICE PAR ACTION", font=F(B, 16), fill=IV)
            d.text((x0 + 22, y + 44), "FCFA", font=F(M, 15), fill=GRIS)
            vals = list(zip(c["dividende"], c["bnpa"])); mxv = max(max(a, b) for a, b in vals) * 1.15
            gx0_, gx1_, gy0_, gy1_ = x0 + 26, x0 + pw - 20, y + 100, y + ph - 44; sl = (gx1_ - gx0_) / n; bw_ = sl * .32
            for i, (dv, bp) in enumerate(vals):
                cx = gx0_ + sl * (i + .5)
                for j, (v, col) in enumerate(((bp, BARRE_CA), (dv, OR))):
                    bx = cx - bw_ - 2 + j * (bw_ + 4); top = gy1_ - (gy1_ - gy0_) * max(v, 0) / mxv
                    d.rounded_rectangle((bx, top, bx + bw_, gy1_), 4 if gy1_ - top > 8 else 0, fill=col)
                    if j == 1: d.text((bx + bw_ / 2, top - 4), fr(v, 1 if 0 < v < 10 else 0), font=F(B, 13), fill=OR, anchor="ms")
                    elif v < 0: d.text((bx + bw_ / 2, top - 4), fr(v, 0), font=F(B, 13), fill=ROUGE, anchor="ms")   # BNPA négatif (31/12/2026)
                d.text((cx, gy1_ + 10), str(c["annees"][i]), font=F(B, 14), fill=GRIS, anchor="ma")
            for jj, (lab, col) in enumerate((("dividende", OR), ("bénéfice / action", BARRE_CA))):
                tl = d.textlength(lab, font=F(M, 14)); yy_ = y + 50 + jj * 20
                d.text((x0 + pw - 20, yy_), lab, font=F(M, 14), fill=GRIS, anchor="ra")
                d.rectangle((x0 + pw - 20 - tl - 18, yy_ + 4, x0 + pw - 20 - tl - 6, yy_ + 16), fill=col)
        else:
            d.text((x0 + 22, y + 20), "RENTABILITÉ DES FONDS PROPRES (ROE)", font=F(B, 16), fill=IV)
            r = c["roe"]; d.text((x0 + 22, y + 44), f"{fr(r[0],1)} % en {a0}, {fr(r[-1],1)} % en {a1}", font=F(M, 15), fill=GRIS)
            gx0_, gx1_, gy0_, gy1_ = x0 + 40, x0 + pw - 40, y + 96, y + ph - 50; mxr = max(r) * 1.15
            pts = [(gx0_ + (gx1_ - gx0_) * i / (n - 1), gy1_ - (gy1_ - gy0_) * max(v, 0) / mxr) for i, v in enumerate(r)]
            d.polygon(pts + [(pts[-1][0], gy1_), (pts[0][0], gy1_)], fill=(196, 134, 28, 38))
            d.line(pts, fill=OR, width=4, joint="curve")
            for i, (px, py) in enumerate(pts):
                d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=OR)
                d.text((px, py - 12), fr(r[i], 1), font=F(B, 15), fill=FORET, anchor="ms")
                d.text((px, gy1_ + 18), str(c["annees"][i]), font=F(B, 14), fill=GRIS, anchor="ma")
    y += ph + 18
    # lecture
    fl = F(M, 21); L = wrap(d, c["lecture"], fl, W - 2 * m - 56)[:4]
    h = 52 + 29 * len(L) + 18
    d.rounded_rectangle((m, y, W - m, y + h), 24, fill=FORET)
    d.text((m + 28, y + 18), "LA LECTURE CAMPUS BOURSE", font=F(B, 18), fill=(232, 168, 62)); yy = y + 50
    for ln in L: d.text((m + 28, yy), ln, font=fl, fill=(247, 243, 234)); yy += 29
    # pied
    d.text((m, H - 64), TAG, font=F(B, 18), fill=IV)
    d.text((m, H - 38), "Données publiées par la société. Pas un conseil en investissement.", font=F(M, 15), fill=GRIS)
    d.text((W - m, H - 50), "campusbourse.com", font=F(B, 22), fill=IV, anchor="ra")
    if y + h > H - 80: print("ATTENTION : la lecture déborde, raccourcis-la", file=sys.stderr)
    im.save(out, optimize=True)

if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]); print("ok")
