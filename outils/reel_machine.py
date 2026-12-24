"""Reel « LA MACHINE À REMONTER LE TEMPS » (1080x1920, 30 i/s, ~30 s, musique douce originale).
Nouveau format proposé le 15/12/2026 : « Tu mets 100 000 F dans <société> à <date>. Combien aujourd'hui ? »
Chiffres = machine.json, tirés des bulletins officiels de la cote (cours, dividendes, divisions). Aucune donnée ajoutée.
Constat passé, pas une prévision. Dividendes bruts, hors frais et impôts.

machine.json : {"symbole","nom","date_achat_txt","prix_achat","nb_achat","date_fin_txt","prix_fin","ratio_division",
               "date_division_txt","dividendes":[[annee_versement, montant_par_action_detenue_total], ...]}
Usage : python3 -I outils/reel_machine.py machine.json out.mp4 [--images prefixe] [--sans-musique]
"""
import json, os, sys, math, subprocess, tempfile, shutil
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import (W, H, F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG,
                      fr, ease, back, fond, mention, encode)
from logo import badge

LABEL = "LA MACHINE À REMONTER LE TEMPS"
MENT = "Constat passé, pas une prévision. Dividendes bruts, hors frais et impôts. Pas un conseil en investissement."
def F0(x): return fr(x, 0)
def A(a): return int(255 * max(0, min(1, a)))

def centre(d, y, txt, f, col, a=1.0):
    if a > 0: d.text((W // 2, y), txt, font=f, fill=col + (A(a),), anchor="mm")

def boite(d, y0, y1, a=1.0, col=CARTE):
    d.rounded_rectangle((70, y0, W - 70, y1), 36, fill=col + (A(a),), outline=BORD + (A(a),), width=3)

def s_accroche(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    centre(d, 470, c["date_achat_txt"].upper(), F(B, 40), OR, ease(t / .4))
    centre(d, 600, "Tu mets", F(M, 64), GRIS, ease((t - .2) / .4))
    s = back((t - .4) / .6)
    if s > 0: centre(d, 740, "100 000 F", F(MB, int(150 * s)), FORET)
    centre(d, 880, f"dans {c['nom']}.", F(MB, 70), FORET, ease((t - .8) / .4))
    a = ease((t - 1.6) / .5)
    centre(d, 1150, "Combien tu as", F(MB, 84), OR, a); centre(d, 1250, "aujourd'hui ?", F(MB, 84), OR, a)
    if t > 2.2: centre(d, 1450, "?", F(MB, int(180 + 20 * math.sin(t * 6))), FORET, .25)
    mention(d, txt=MENT); return im

def s_achat(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    centre(d, 380, c["date_achat_txt"], F(B, 40), OR)
    boite(d, 470, 1100, ease(t / .4))
    centre(d, 560, "Prix d'une action", F(M, 44), GRIS, ease(t / .4))
    centre(d, 660, F0(c["prix_achat"]) + " F", F(MB, 96), FORET, ease((t - .2) / .4))
    centre(d, 800, "Tu peux en acheter", F(M, 44), GRIS, ease((t - .6) / .4))
    n = int(round(c["nb_achat"] * ease((t - .8) / .8)))
    centre(d, 920, f"{n} actions", F(MB, 110), OR, ease((t - .8) / .3))
    reste = 100000 - c["nb_achat"] * c["prix_achat"]
    centre(d, 1040, f"{F0(c['nb_achat'] * c['prix_achat'])} F investis · {F0(reste)} F en poche", F(M, 34), GRIS, ease((t - 1.8) / .4))
    if c.get("ratio_division"):
        a = ease((t - 2.6) / .5)
        boite(d, 1180, 1560, a, col=(14, 42, 35))
        centre(d, 1250, c["date_division_txt"], F(B, 36), OR, a)
        centre(d, 1330, f"1 action devient {c['ratio_division']}", F(MB, 62), CARTE, a)
        n2 = c["nb_achat"] * c["ratio_division"]
        centre(d, 1460, f"{c['nb_achat']}  à  {n2} actions", F(MB, 84), OR, ease((t - 3.1) / .5))
    mention(d, txt=MENT); return im

def compteur(d, y, v, t0, t, taille=130, col=FORET):
    x = v * ease((t - t0) / 1.4); centre(d, y, F0(x) + " F", F(MB, taille), col, ease((t - t0) / .3))

def s_cours(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    n = c["nb_achat"] * (c.get("ratio_division") or 1)
    centre(d, 380, c["date_fin_txt"], F(B, 40), OR)
    boite(d, 470, 1000, ease(t / .4))
    centre(d, 560, "Cours d'aujourd'hui", F(M, 44), GRIS, ease(t / .4))
    centre(d, 660, F0(c["prix_fin"]) + " F", F(MB, 96), FORET, ease((t - .2) / .4))
    centre(d, 790, f"{n} actions × {F0(c['prix_fin'])} F", F(M, 44), GRIS, ease((t - .6) / .4))
    compteur(d, 910, n * c["prix_fin"], .9, t, 120)
    a = ease((t - 2.6) / .5)
    centre(d, 1180, "Et ce n'est pas tout…", F(MB, 70), OR, a)
    mention(d, txt=MENT); return im

def s_dividendes(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    centre(d, 380, "Chaque année, la société t'a versé", F(M, 46), GRIS, ease(t / .4))
    centre(d, 460, "un dividende", F(MB, 80), FORET, ease(t / .4))
    dv = c["dividendes"]; mx = max(v for _, v in dv); n = len(dv); bw = 130; gap = (W - 160 - n * bw) / (n - 1); base = 1150
    for k, (an, v) in enumerate(dv):
        a = ease((t - .5 - .35 * k) / .5); x = 80 + k * (bw + gap); h = 480 * v / mx * a
        d.rounded_rectangle((x, base - h, x + bw, base), 18, fill=OR + (A(a),))
        d.text((x + bw / 2, base - h - 40), F0(v) + " F", font=F(B, 34), fill=FORET + (A(a),), anchor="mm")
        d.text((x + bw / 2, base + 45), str(an), font=F(B, 36), fill=GRIS + (A(a),), anchor="mm")
    tot = sum(v for _, v in dv); t0 = .5 + .35 * n + .3
    centre(d, 1340, "Total encaissé", F(M, 46), GRIS, ease((t - t0) / .3))
    compteur(d, 1450, tot, t0, t, 120, OR)
    mention(d, txt=MENT); return im

def s_total(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    n = c["nb_achat"] * (c.get("ratio_division") or 1)
    val = n * c["prix_fin"]; div = sum(v for _, v in c["dividendes"]); reste = 100000 - c["nb_achat"] * c["prix_achat"]
    tot = val + div + reste
    centre(d, 400, "Tes 100 000 F sont devenus", F(M, 52), GRIS, ease(t / .4))
    s = back((t - .3) / .7)
    if s > 0: centre(d, 580, F0(tot * ease((t - .3) / 1.2)) + " F", F(MB, int(150 * s)), FORET)
    a = ease((t - 1.6) / .5); boite(d, 740, 1130, a)
    for k, (lab, v) in enumerate([("Actions aujourd'hui", val), ("Dividendes encaissés", div), ("Reste en poche", reste)]):
        y = 810 + k * 110
        if a > 0:
            d.text((120, y), lab, font=F(M, 42), fill=GRIS + (A(a),), anchor="lm")
            d.text((W - 120, y), F0(v) + " F", font=F(B, 46), fill=FORET + (A(a),), anchor="rm")
    b = ease((t - 2.4) / .5)
    centre(d, 1260, f"Soit {fr(tot / 100000, 1)} fois la mise", F(MB, 66), OR, b)
    centre(d, 1350, f"en {c['duree_txt']}.", F(MB, 66), OR, b)
    centre(d, 1500, "Le passé ne garantit rien pour demain.", F(B, 38), ROUGE, ease((t - 3.2) / .5))
    mention(d, txt=MENT); return im

def s_question(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    centre(d, 560, "À toi de choisir", F(M, 56), GRIS, ease(t / .4))
    for k, l in enumerate(["Quelle société", "dans la machine", "demain ?"]):
        centre(d, 700 + k * 110, l, F(MB, 92), FORET, ease((t - .3 - .2 * k) / .4))
    a = ease((t - 1.3) / .5); s = 1 + .03 * math.sin(t * 5) * (t > 1.8)
    txt = "Écris son nom en commentaire 👇".replace(" 👇", ""); fb = F(B, int(46 * s)); tw = d.textlength(txt, font=fb)
    d.rounded_rectangle((W / 2 - tw / 2 - 60, 1100, W / 2 + tw / 2 + 60, 1210), 55, fill=FORET + (A(a),))
    d.text((W / 2, 1155), txt, font=fb, fill=OR + (A(a),), anchor="mm")
    centre(d, 1300, "La plus demandée passe demain.", F(M, 44), GRIS, ease((t - 1.8) / .4))
    mention(d, txt=MENT); return im

def s_fin(c, t, T):
    im = fond(False); a = ease(t / .6)
    lg = badge(200); im.paste(lg, ((W - lg.width) // 2, 440), lg); d = ImageDraw.Draw(im, "RGBA")
    centre(d, 780, "Toutes les sociétés cotées,", F(M, 46), GRIS, a)
    centre(d, 860, "leur historique et leurs chiffres", F(M, 46), GRIS, a)
    b = ease((t - .5) / .6); cta = essai.cta(); s = 1 + .025 * math.sin(t * 5) * (t > 1.1); fb = F(B, int(50 * s))
    tw = d.textlength(cta, font=fb)
    d.rounded_rectangle((W / 2 - tw / 2 - 70, 1000, W / 2 + tw / 2 + 70, 1120), 60, fill=FORET + (A(b),))
    d.text((W / 2, 1060), cta, font=fb, fill=OR + (A(b),), anchor="mm")
    centre(d, 1210, "campusbourse.com", F(MB, 54), FORET, b)
    d.text((W // 2, H - 150), "Investissez avec méthode. Construisez avec vision.", font=F(B, 30), fill=OR, anchor="mm")
    d.text((W // 2, H - 110), TAG, font=F(B, 22), fill=FORET, anchor="mm")
    mention(d, txt=MENT); return im

def scenes(c):
    return [(s_accroche, 3.4), (s_achat, 5.0 if c.get("ratio_division") else 3.2), (s_cours, 4.0),
            (s_dividendes, 2.5 + .35 * len(c["dividendes"]) + 1.6), (s_total, 5.2), (s_question, 3.6), (s_fin, 3.0)]

def main(c, out, musique=True):
    S = scenes(c); tmpd = tempfile.mkdtemp(); files = []
    for k, (f, T) in enumerate(S):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(S) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); musique_douce.ecrire(wav, musique_douce.piste(sum(T for _, T in S), "machine"))
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out, round(sum(T for _, T in S), 1), "s")

if __name__ == "__main__":
    a = sys.argv; c = json.load(open(a[1]))
    if "--images" in a:
        pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(scenes(c)): f(c, T - .05, T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok")
    else:
        main(c, a[2], "--sans-musique" not in a)
