"""Reel de la FICHE SOCIÉTÉ DU JOUR pour Facebook (1080x1920, 30 i/s, ~25 s, thème clair, musique douce originale).
Validé par l'utilisateur le 15/12/2026 : la fiche de 16h00 part en Reel sur Facebook ; LinkedIn garde les images.

Usage : python3 -I outils/reel_fiche.py <fiche.json> <sortie.mp4> --accroche "<1re ligne de facebook.txt>"
        [--detention <detention.png>] [--images <prefixe>] [--sans-musique]
Chiffres = fiche.json (mêmes que la fiche image) : cours, PER (cours ÷ dernier BNPA), rendement (dernier dividende ÷
cours), ROE, chiffre d'affaires / PNB et résultat net sur 5 exercices, lecture. Aucune donnée ajoutée.
Scènes : accroche · 4 chiffres clés · chiffre d'affaires · résultat net · la lecture · le cours dans le temps
(image 2, si fournie) · fin.
"""
import json, os, sys, math, subprocess, tempfile, shutil, wave
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import (W, H, F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG,
                      fr, ease, back, fond, mention, encode)
from logo import badge

LABEL = "FICHE SOCIÉTÉ DU JOUR"

def lignes(d, txt, font, mw):
    out, cur = [], ""
    for w in txt.replace(" %", "\u00a0%").split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= mw: cur = t
        else: out.append(cur); cur = w
    return out + ([cur] if cur else [])

def s_accroche(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    tag = f"BRVM · {c['symbole']} · {c['secteur'].upper()}"
    tw = d.textlength(tag, font=F(B, 26)); d.rounded_rectangle((W / 2 - tw / 2 - 26, 420, W / 2 + tw / 2 + 26, 476), 28, fill=FORET)
    d.text((W // 2, 448), tag, font=F(B, 26), fill=OR, anchor="mm")
    fn = 84
    while d.textlength(c["nom"], font=F(MB, fn)) > W - 120: fn -= 4
    d.text((W // 2, 590), c["nom"], font=F(MB, fn), fill=FORET, anchor="mm")
    a = ease((t - .4) / .6); y = 760
    for ln in lignes(d, c["accroche"], F(MB, 58), W - 140)[:4]:
        d.text((W // 2, y + 30 * (1 - a)), ln, font=F(MB, 58), fill=OR + (int(255 * a),), anchor="mm"); y += 80
    mention(d); return im

def s_cles(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 300), c["nom"], font=F(MB, 52), fill=FORET, anchor="mm")
    d.text((W // 2, 360), f"Cours du {c['date_cours']}", font=F(M, 32), fill=GRIS, anchor="mm")
    tiles = [("COURS", c["cours"], lambda v: f"{fr(v, 0)} F"), ("PER", c["per"], (lambda v: f"{fr(v, 1)}x") if c["per"] > 0 else (lambda v: "n.s.")),
             ("RENDEMENT", c["rdt"], lambda v: f"{fr(v, 1)} %"), (f"ROE {c['annees'][-1]}", c["roe"][-1], lambda v: f"{fr(v, 1)} %")]
    for i, (lab, val, f) in enumerate(tiles):
        a = back((t - .15 * i) / .5)
        if a <= 0: continue
        r, q = divmod(i, 2); x0 = 70 + q * 480; y0 = 460 + r * 430
        cx, cy = x0 + 225, y0 + 190; w2, h2 = 225 * a, 190 * a
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), 36, fill=CARTE, outline=BORD, width=3)
        if a > .85:
            k = ease((t - .15 * i - .3) / .9)
            d.text((cx, y0 + 90), lab, font=F(B, 30), fill=GRIS, anchor="mm")
            d.text((cx, y0 + 215), f(val * k), font=F(MB, 76), fill=FORET, anchor="mm")
    mention(d); return im

def barres(titre, sous, vals, annees, unite, c, t, T, rouge_baisse=True):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 300), titre, font=F(MB, 54), fill=FORET, anchor="mm")
    d.text((W // 2, 362), sous, font=F(M, 30), fill=GRIS, anchor="mm")
    x0, x1, yb, yt = 110, W - 110, 1420, 560; n = len(vals); slot = (x1 - x0) / n; bw = slot * .62
    vmax = max(max(vals), 1e-9); vmin = min(0, min(vals))
    zero = yb - (yb - yt) * (0 - vmin) / (vmax - vmin)
    dy = 70 if vmin < 0 else 0   # barre négative : son libellé passe sous yb, on descend les années (22/12/2026)
    d.line((x0 - 20, zero, x1 + 20, zero), fill=BORD, width=4)
    for i, v in enumerate(vals):
        a = ease((t - .18 * i) / .7)
        if a <= 0: continue
        cx = x0 + slot * (i + .5); h = (yb - yt) * abs(v) / (vmax - vmin) * a
        baisse = i > 0 and v < vals[i - 1]
        col = ROUGE if (rouge_baisse and (baisse or v < 0)) else FORET
        top, bot = (zero - h, zero) if v >= 0 else (zero, zero + h)
        d.rounded_rectangle((cx - bw / 2, top, cx + bw / 2, bot), 18, fill=col)
        if a > .9:
            d.text((cx, (top - 38) if v >= 0 else (bot + 38)), f"{fr(v, 1)}", font=F(MB, 38), fill=col, anchor="mm")
        d.text((cx, yb + 60 + dy), str(annees[i]), font=F(B, 34), fill=FORET, anchor="mm")
    d.text((W // 2, yb + 130 + dy), unite, font=F(M, 28), fill=GRIS, anchor="mm")
    mention(d); return im

def s_ca(c, t, T):
    return barres(c.get("libelle_ca", "Chiffre d'affaires"), f"De {c['annees'][0]} à {c['annees'][-1]}", c["ca"], c["annees"], "en milliards de FCFA", c, t, T, rouge_baisse=True)

def s_rn(c, t, T):
    return barres("Résultat net", "En rouge : les années de recul", c["rn"], c["annees"], "en milliards de FCFA", c, t, T)

def s_lecture(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    a = ease(t / .6)
    d.rounded_rectangle((70, 520, W - 70, 1380), 44, fill=FORET + (int(255 * a),))
    d.text((W // 2, 620), "LA LECTURE CAMPUS BOURSE", font=F(B, 32), fill=OR + (int(255 * a),), anchor="mm")
    y = 730
    for ln in lignes(d, c["lecture"], F(M, 44), W - 220)[:9]:
        d.text((W // 2, y), ln, font=F(M, 44), fill=CARTE + (int(255 * a),), anchor="mm"); y += 66
    mention(d); return im

def s_detention(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 300), "Et dans le temps ?", font=F(MB, 58), fill=FORET, anchor="mm")
    d.text((W // 2, 365), "Part des périodes de détention terminées en gain", font=F(M, 30), fill=GRIS, anchor="mm")
    img = c["_det"]; z = 1 + .05 * ease(t / T); w = int(980 * z); h = int(img.height * w / img.width)
    im.paste(img.resize((w, h), Image.LANCZOS), ((W - w) // 2, 430 - (h - int(img.height * 980 / img.width)) // 2))
    d = ImageDraw.Draw(im, "RGBA"); mention(d); return im

def s_fin(c, t, T):
    im = fond(False); a = ease(t / .6)
    lg = badge(200); im.paste(lg, ((W - lg.width) // 2, 420), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 760), "Les 5 exercices de chaque société cotée", font=F(M, 44), fill=GRIS + (int(255 * a),), anchor="mm")
    d.text((W // 2, 850), "Une fiche par jour", font=F(MB, 80), fill=FORET + (int(255 * a),), anchor="mm")
    b = ease((t - .5) / .6); cta = essai.cta(); tw = d.textlength(cta, font=F(B, 50))
    s = 1 + .025 * math.sin(t * 5) * (t > 1.1); w2 = (tw + 140) * s / 2
    d.rounded_rectangle((W / 2 - w2, 1000, W / 2 + w2, 1120), 60, fill=FORET + (int(255 * b),))
    d.text((W / 2, 1060), cta, font=F(B, int(50 * s)), fill=OR + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1210), "campusbourse.com", font=F(MB, 54), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, H - 150), "Investissez avec méthode. Construisez avec vision.", font=F(B, 30), fill=OR, anchor="mm")
    d.text((W // 2, H - 110), TAG, font=F(B, 22), fill=FORET, anchor="mm")
    mention(d); return im

def preparer(path, accroche, det=None):
    c = json.load(open(path, encoding="utf-8"))
    c["accroche"] = accroche
    c["per"] = c["cours"] / c["bnpa"][-1] if c["bnpa"][-1] > 0 else 0
    c["rdt"] = 100 * c["dividende"][-1] / c["cours"]
    if det and os.path.exists(det): c["_det"] = Image.open(det).convert("RGB")
    return c

def scenes(c):
    S = [(s_accroche, 3.0), (s_cles, 4.4), (s_ca, 4.0), (s_rn, 4.4), (s_lecture, 4.6)]
    if "_det" in c: S.append((s_detention, 3.6))
    return S + [(s_fin, 3.0)]

def main(c, out, musique=True):
    S = scenes(c); tmpd = tempfile.mkdtemp(); files = []
    for k, (f, T) in enumerate(S):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(S) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); musique_douce.ecrire(wav, musique_douce.piste(sum(T for _, T in S), "fiche"))
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out, round(sum(T for _, T in S), 1), "s")

if __name__ == "__main__":
    a = sys.argv
    acc = a[a.index("--accroche") + 1]; det = a[a.index("--detention") + 1] if "--detention" in a else None
    c = preparer(a[1], acc, det)
    if "--images" in a:
        pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(scenes(c)): f(c, T - .05, T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok")
    else:
        main(c, a[2], "--sans-musique" not in a)
