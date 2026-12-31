"""Reel « Campus Bourse » de 20h (avantages, solution, fidélisation) — 1080x1920, ~20 s, thème clair, vraie capture animée.

Usage : python3 -I outils/reel_produit.py <reel.json> <sortie.mp4> [--images <prefixe>] [--sans-musique]
reel.json = {
  "accroche": "Tu lis encore les rapports annuels à la main ?",      # ≤ 60 caractères, visible dès la 1re image
  "probleme": ["Des centaines de pages par société", "Des calculs refaits à chaque fois"],   # 2 lignes courtes
  "solution": "Le cours et la tendance du mois de chaque société, en un écran",
  "capture": "campus-bourse/captures/sources/m_cours_evolution.jpg",   # UNIQUEMENT une capture de CAPTURES_AUTORISEES
  "benefices": ["Les comptes sur 5 exercices", "Les ratios déjà calculés", "Sur téléphone et ordinateur"],   # 3, ≤ 34 car.
  "fin": "Essai gratuit 7 jours"
}
Les captures montrant un statut, un verdict, un score ou un prix pour une société nommée sont INTERDITES dans les posts.
"""
import json, os, sys, math, subprocess, tempfile, shutil, datetime, wave
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import (W, H, FPS, F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG,
                      ease, back, wrap, fond, carte, mention, encode)
from logo import badge

CAPTURES_AUTORISEES = {"m_cours_evolution.jpg", "m_indices_brvm.jpg", "m_barometre.jpg", "m_volatilite_support.jpg",
                       "m_tendance_volatilite.jpg", "trajectoire-5-ans.png", "dividende-rendement.png", "portefeuille-synthese.png",
                       "lecture-long-terme.png", "repartition-sectorielle.png", "comparer-ratios.png", "marche-indices.png", "comparer-croissance.png", "comparer-projections.png"}  # capture réelle de l'utilisateur (captures/sources), valeur projetée et verdict masqués
MENT = "Pas un conseil en investissement."
LAB = "CAMPUS BOURSE"

def s_accroche(c, t, T):
    im = fond(label=LAB); d = ImageDraw.Draw(im, "RGBA")
    f = F(MB, 96); L = wrap(d, c["accroche"], f, W - 160)
    while len(L) > 4: f = F(MB, f.size - 8); L = wrap(d, c["accroche"], f, W - 160)
    y = 860 - len(L) * (f.size + 16) / 2
    for ln in L: d.text((W // 2, y), ln, font=f, fill=FORET, anchor="mt"); y += f.size + 16
    a = ease((t - .4) / .6); d.rounded_rectangle((W // 2 - 90 * a, y + 40, W // 2 + 90 * a, y + 50), 5, fill=OR)
    mention(d, txt=MENT); return im

def croix(d, x, y, r, col, ok):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    if ok: d.line([(x - r * .45, y), (x - r * .1, y + r * .38), (x + r * .5, y - r * .35)], fill=CARTE, width=7, joint="curve")
    else:
        k = r * .38; d.line([(x - k, y - k), (x + k, y + k)], fill=CARTE, width=7); d.line([(x - k, y + k), (x + k, y - k)], fill=CARTE, width=7)

def s_probleme(c, t, T):
    im = fond(label=LAB); d = ImageDraw.Draw(im, "RGBA")
    d.text((80, 520), "AUJOURD'HUI", font=F(B, 32), fill=ROUGE, anchor="lm")
    for i, ln in enumerate(c["probleme"][:2]):
        a = back((t - .2 - i * .45) / .5)
        if a <= 0: continue
        y = 620 + i * 230; dx = int((1 - min(a, 1)) * 500)
        carte(im, (60 + dx, y, W - 60 + dx, y + 190), 28); d = ImageDraw.Draw(im, "RGBA")
        croix(d, 140 + dx, y + 95, 38, ROUGE, False)
        f = F(B, 40); L = wrap(d, ln, f, W - 330)
        yy = y + 95 - (len(L) * 50) / 2
        for l in L: d.text((210 + dx, yy), l, font=f, fill=FORET, anchor="lt"); yy += 50
    mention(d, txt=MENT); return im

_CAP = {}
def capture(path):
    if path not in _CAP:
        im = Image.open(path).convert("RGB"); sw = 560
        _CAP[path] = im.resize((sw, int(im.height * sw / im.width)), Image.LANCZOS)
    return _CAP[path]

def s_solution(c, t, T):
    im = fond(label=LAB); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 250), "LA SOLUTION", font=F(B, 32), fill=VERT, anchor="mm")
    f = F(MB, 50); L = wrap(d, c["solution"], f, W - 160); y = 300
    for ln in L: d.text((W // 2, y), ln, font=f, fill=FORET, anchor="mt"); y += 62
    cap = capture(c["capture"]); fw, fh = 600, 1080; fx = (W - fw) // 2; fy = max(y + 40, 470)
    fh = min(fh, H - 200 - fy)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((fx, fy + 16, fx + fw, fy + fh + 16), 56, fill=(14, 42, 35, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((fx, fy, fx + fw, fy + fh), 56, fill=(18, 24, 22))
    vw, vh = fw - 40, fh - 40; vx, vy = fx + 20, fy + 20
    p = ease((t - .6) / (T - 1.4)); off = int(max(0, cap.height - vh) * p)
    view = cap.crop((0, off, cap.width, off + min(vh, cap.height)))
    if view.width != vw: view = view.resize((vw, int(view.height * vw / view.width)))
    m = Image.new("L", view.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, view.width, view.height), 40, fill=255)
    im.paste(view, (vx, vy), m); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((W // 2 - 60, fy + 34, W // 2 + 60, fy + 46), 6, fill=(18, 24, 22))
    mention(d, txt="Capture réelle de campusbourse.com. " + MENT); return im

def s_benefices(c, t, T):
    im = fond(label=LAB); d = ImageDraw.Draw(im, "RGBA")
    d.text((80, 470), "AVEC CAMPUS BOURSE", font=F(B, 32), fill=VERT, anchor="lm")
    for i, ln in enumerate(c["benefices"][:3]):
        a = back((t - .2 - i * .4) / .5)
        if a <= 0: continue
        y = 560 + i * 220; dx = int((1 - min(a, 1)) * 500)
        carte(im, (60 + dx, y, W - 60 + dx, y + 180), 28); d = ImageDraw.Draw(im, "RGBA")
        croix(d, 140 + dx, y + 90, 38, VERT, True)
        d.text((210 + dx, y + 90), ln, font=F(B, 42), fill=FORET, anchor="lm")
    mention(d, txt=MENT); return im

def s_fin(c, t, T):
    im = fond(False); a = ease(t / .6)
    lg = badge(200); im.paste(lg, ((W - lg.width) // 2, 420), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 760), "Les sociétés cotées à la BRVM,", font=F(M, 44), fill=GRIS + (int(255 * a),), anchor="mm")
    d.text((W // 2, 840), "analysées pour toi", font=F(MB, 76), fill=FORET + (int(255 * a),), anchor="mm")
    b = ease((t - .5) / .6); cta = (essai.cta() if re.search(r"essai gratuit \d+ jours?", c.get("fin", ""), re.I) or not c.get("fin") else c["fin"]); fb = F(B, 50); tw = d.textlength(cta, font=fb)
    s = 1 + .025 * math.sin(t * 5) * (t > 1.1); w2 = (tw + 140) * s / 2
    d.rounded_rectangle((W / 2 - w2, 990, W / 2 + w2, 1110), 60, fill=FORET + (int(255 * b),))
    d.text((W / 2, 1050), cta, font=F(B, int(50 * s)), fill=OR + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1200), "campusbourse.com", font=F(MB, 54), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, H - 150), "Investissez avec méthode. Construisez avec vision.", font=F(B, 30), fill=OR, anchor="mm")
    d.text((W // 2, H - 110), TAG, font=F(B, 22), fill=FORET, anchor="mm")
    mention(d, txt=MENT); return im

SCENES = [(s_accroche, 2.6), (s_probleme, 3.4), (s_solution, 6.0), (s_benefices, 4.0), (s_fin, 3.4)]

def verifier(c):
    assert os.path.basename(c["capture"]) in CAPTURES_AUTORISEES, "capture non autorisée : " + c["capture"]
    assert len(c["accroche"]) <= 70 and len(c["probleme"]) >= 1 and len(c["benefices"]) == 3

import re
def insec(c):
    f = lambda x: re.sub(r" ([?!:;%])", "\u00a0\\1", x) if isinstance(x, str) else [f(y) for y in x] if isinstance(x, list) else x
    return {k: (v if k == "capture" else f(v)) for k, v in c.items()}

def main(src, out, musique=True):
    c = insec(json.load(open(src, encoding="utf-8"))); verifier(c); tmpd = tempfile.mkdtemp(); files = []
    for k, (f, T) in enumerate(SCENES):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(SCENES) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); var = None
        with wave.open(wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musique_douce.SR)
            w.writeframes(musique_douce.piste(sum(T for _, T in SCENES), "produit").tobytes())
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out)

if __name__ == "__main__":
    a = sys.argv
    if "--images" in a:
        c = insec(json.load(open(a[1], encoding="utf-8"))); verifier(c); pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(SCENES): f(c, T * .6 if k == 2 else (T - .05 if k else .02), T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok")
    else:
        main(a[1], a[2], "--sans-musique" not in a)
