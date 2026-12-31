"""Reel « La leçon de discipline » (TikTok 9h00 en semaine, décision de l'utilisateur du 31/12/2026), 1080x1920, 30 i/s, thème sombre, logo.

Usage : python3 -I outils/reel_lecon.py lecon.json sortie.mp4 [--images prefixe] [--sans-musique]
lecon.json :
  numero   : 1
  choc     : [2 à 3 lignes]            le chiffre ou la phrase qui arrête le pouce (la dernière ligne en or)
  regle    : « La règle : … »          1 phrase
  calcul   : [[libellé, valeur], …]    2 à 4 lignes de calcul SIMPLE et JUSTE (vérifié par verifier_calculs du JSON « controle »)
  geste    : « Aujourd'hui : … »       le geste concret à faire dans la journée
  retenir  : 1 phrase
  source   : « Calcul Campus Bourse. » ou la source réelle d'un chiffre
  controle : [[expression python, résultat attendu], …]  facultatif : chaque calcul affiché est recalculé
Interdits : promesse de gain, « devenir riche », « liberté financière », argent facile, revenu complémentaire promis, nom de produit
ou d'opérateur, statistique inventée. On parle de TROUVER l'argent à investir (budget, épargne, dettes, fonds d'urgence), jamais d'en « faire ».
"""
import json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import reel_demo as R
from reel_une import F, B, M, MB, wrap, ease
from PIL import ImageDraw

INTERDITS = ["devenir riche", "liberté financière", "argent facile", "revenu passif garanti", "gagner de l'argent rapidement",
             "rendement garanti", "gain garanti", "achetez", "vendez", "temps réel", "multiplier ton argent"]

def verifier(c):
    t = json.dumps(c, ensure_ascii=False).lower()
    for m in INTERDITS: assert m not in t, f"mot interdit : {m}"
    assert c.get("source"), "ligne source obligatoire"
    for expr, att in c.get("controle", []):
        v = eval(expr, {"__builtins__": {}}, {"round": round})
        assert abs(v - att) < 0.51, f"calcul faux : {expr} = {v}, affiché {att}"

def lignes_centre(d, y, L, f, col, a, gap=1.25):
    for k, l in enumerate(L):
        d.text((R.W // 2, y + k * f.size * gap), l, font=f, fill=col + (R.A(a if not isinstance(a, list) else a[k]),), anchor="mm")

def s_choc(c, t, T, prog):
    im = R.fond(); R.entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA")
    d.text((R.W // 2, 330), f"LA LEÇON DE DISCIPLINE · N° {c['numero']}", font=F(MB, 28), fill=R.OR2 + (255,), anchor="mm")
    L = c["choc"]; f = F(B, 84)
    while max(d.textlength(l, font=f) for l in L) > R.W - 120: f = F(B, f.size - 2)
    y0 = 900 - (len(L) - 1) * f.size * 0.62
    for k, l in enumerate(L):
        a = 1 if k == 0 else ease((t - .4 - .6 * k) / .45)
        d.text((R.W // 2, y0 + k * f.size * 1.25 + 30 * (1 - a)), l, font=f, fill=(R.OR2 if k == len(L) - 1 else R.BLANC) + (R.A(a),), anchor="mm")
    R.pied(d, c); return im

def s_regle(c, t, T, prog):
    im = R.fond(); R.entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .5)
    d.text((R.W // 2, 560), "LA RÈGLE", font=F(B, 34), fill=R.OR2 + (R.A(a),), anchor="mm")
    d.line((R.W // 2 - 60, 610, R.W // 2 + 60, 610), fill=R.OR2 + (R.A(a),), width=4)
    f = F(B, 68); L = wrap(d, c["regle"], f, R.W - 140)
    while len(L) > 5: f = F(B, f.size - 4); L = wrap(d, c["regle"], f, R.W - 140)
    lignes_centre(d, 760, L, f, R.BLANC, [ease((t - .3 - .25 * k) / .5) for k in range(len(L))], 1.3)
    R.pied(d, c); return im

def s_calcul(c, t, T, prog):
    im = R.fond(); R.entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA")
    d.text((R.W // 2, 430), "LE CALCUL", font=F(B, 34), fill=R.OR2 + (R.A(ease(t / .4)),), anchor="mm")
    rows = c["calcul"]; y = 560; n = len(rows)
    for k, (lab, val) in enumerate(rows):
        a = ease((t - .4 - .7 * k) / .5); last = k == n - 1
        h = 190 if last else 150
        d.rounded_rectangle((70, y + 30 * (1 - a), R.W - 70, y + h + 30 * (1 - a)), 28,
                            fill=((40, 34, 14, R.A(a * .9)) if last else (24, 44, 37, R.A(a * .9))), outline=(R.OR2 if last else (60, 90, 78)) + (R.A(a),), width=3)
        fl = F(M, 34); Ll = wrap(d, lab, fl, R.W - 220)
        d.text((R.W // 2, y + 48 + 30 * (1 - a)), Ll[0], font=fl, fill=R.PALE + (R.A(a),), anchor="mm")
        fv = F(B, 74 if last else 60)
        while d.textlength(val, font=fv) > R.W - 200: fv = F(B, fv.size - 4)
        d.text((R.W // 2, y + (122 if last else 104) + 30 * (1 - a)), val, font=fv, fill=(R.OR2 if last else R.BLANC) + (R.A(a),), anchor="mm")
        y += h + 34
    R.pied(d, c); return im

def s_geste(c, t, T, prog):
    im = R.fond(); R.entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .5)
    d.text((R.W // 2, 560), "TON GESTE DU JOUR", font=F(B, 34), fill=R.OR2 + (R.A(a),), anchor="mm")
    f = F(B, 62); L = wrap(d, c["geste"], f, R.W - 160)
    while len(L) > 5: f = F(B, f.size - 4); L = wrap(d, c["geste"], f, R.W - 160)
    lignes_centre(d, 720, L, f, R.BLANC, [ease((t - .3 - .25 * k) / .5) for k in range(len(L))], 1.3)
    fr = F(M, 40); Lr = wrap(d, c["retenir"], fr, R.W - 160)
    lignes_centre(d, 760 + len(L) * f.size * 1.3 + 80, Lr, fr, R.OR2, ease((t - 1.4) / .6), 1.3)
    R.pied(d, c); return im

def scenes(c):
    S = [(s_choc, 1.4 + .6 * len(c["choc"]) + 1.2), (s_regle, 4.0)]
    if c.get("calcul"): S.append((s_calcul, 1.2 + .7 * len(c["calcul"]) + 2.2))
    S += [(s_geste, 4.6), (R.s_fin, 3.4)]
    return S

def reel(c, out, musique=True):
    R.scenes = lambda cc: scenes(cc)
    R.reel(c, out, musique)

import re
def nb(x):
    if isinstance(x, list): return [nb(i) for i in x]
    if not isinstance(x, str): return x
    x = re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", x); x = re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", x)
    return re.sub(r"(\d) (F|%|FCFA|mois|jours|ans)\b", "\\1\u00a0\\2", x)

if __name__ == "__main__":
    a = sys.argv[1:]; c = json.load(open(a[0], encoding="utf-8")); verifier(c)
    for k in ("choc", "regle", "calcul", "geste", "retenir"): c[k] = nb(c.get(k, []))
    c.setdefault("cta_fin", ["Discipline aujourd'hui,", "décisions éclairées demain."])
    c.setdefault("mention", "Éducation financière. Pas un conseil en investissement.")
    if "--clair" in a:
        R.CLAIR = True; R.BLANC, R.PALE, R.OR2, R.BG = R._FORET, R._GRIS, R.OR, (247, 243, 234)
    if "--images" in a:
        S = scenes(c); tot = sum(T for _, T in S); t0 = 0
        for k, (f, T) in enumerate(S):
            f(c, T * .85, T, lambda t, t0=t0: (t0 + t) / tot).convert("RGB").save(f"{a[a.index('--images') + 1]}_{k}.jpg", quality=90); t0 += T
        print("ok images")
    else:
        reel(c, a[1], "--sans-musique" not in a)
