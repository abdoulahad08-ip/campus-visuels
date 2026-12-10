"""Vidéo verticale (1080x1920, 30 i/s, ~24 s) du bilan de séance BRVM, à partir du même bilan.json que outils/bilan_seance.py.
Usage : python3 -I outils/video_bilan.py <bilan.json> <sortie.mp4> [--sans-musique]
(par défaut : musique douce originale ajoutée, voir outils/musique_douce.py)
Sans son (ajouter un son dans TikTok). Mêmes règles que le bilan : chiffres vérifiés, aucune source, aucun statut de société."""
import json, os, sys, subprocess, math, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge
def F(n, s):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, n)
        if os.path.exists(p): return ImageFont.truetype(p, s)
B, M, MB = "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Montserrat-Bold.ttf"
W, H, FPS = 1080, 1920, 30
NUIT, EMER, CARTE, BORD = (7, 24, 19), (24, 96, 66), (15, 40, 32), (40, 74, 60)
OR, IV, GRIS, VERT, ROUGE, NEUTRE = (232, 168, 62), (246, 241, 228), (170, 186, 178), (56, 196, 128), (240, 96, 84), (130, 146, 138)
TAG = "Campus Bourse | La référence de l'analyse fondamentale à la BRVM"
# Thème CLAIR par défaut depuis le 10 déc 2026 (identité commune des Reels : La une, bilan, 20h). « --sombre » = ancien thème.
if "--sombre" not in sys.argv:
    NUIT, EMER, CARTE, BORD = (247, 243, 234), (222, 230, 222), (255, 255, 255), (228, 221, 205)
    OR, IV, GRIS, VERT, ROUGE, NEUTRE = (196, 134, 28), (14, 42, 35), (112, 122, 116), (31, 138, 91), (214, 72, 59), (150, 156, 150)

def fr(x, d=2, signe=False):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", " ")
    return (("+" if x > 0 else "−" if x < 0 else "") if signe else ("−" if x < 0 else "")) + s
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def wrap(d, t, f, mw):
    L, cur = [], ""
    for w in t.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > mw: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return L + [cur]

_BG = None
def fond():
    global _BG
    if _BG is None:
        import numpy as np
        xx, yy = np.meshgrid(np.arange(W), np.arange(H))
        g = np.clip(1 - np.hypot((xx - W * .8) / W, (yy - H * .1) / H) * 1.5, 0, 1)[..., None] * .55
        _BG = Image.fromarray((np.array(NUIT) + (np.array(EMER) - np.array(NUIT)) * g).astype("uint8"))
        lg = badge(96); _BG.paste(lg, (64, 70), lg)
        d = ImageDraw.Draw(_BG)
        d.text((W - 64, 118), "BILAN DE SÉANCE", font=F(B, 26), fill=OR, anchor="rm")
    return _BG.copy()

def pied(d, a=1.0):
    al = int(255 * a)
    d.text((W // 2, H - 150), "campusbourse.com", font=F(B, 40), fill=IV + (al,), anchor="mm")
    d.text((W // 2, H - 96), TAG, font=F(B, 22), fill=IV + (int(al * .85),), anchor="mm")
    d.text((W // 2, H - 62), "Information et éducation financière. Pas un conseil en investissement.", font=F(M, 19), fill=GRIS + (al,), anchor="mm")

def tri(d, x, y, s, up, col):
    d.polygon([(x, y + s), (x + s, y + s), (x + s / 2, y)] if up else [(x, y), (x + s, y), (x + s / 2, y + s)], fill=col)

def scene_accroche(c, t, T):
    """Accroche des 2 premières secondes (rétention TikTok/Reels) : visible dès la 1re image, sans fondu d'entrée.
    Texte = c["accroche_video"] (≤ 60 caractères, un fait VÉRIFIÉ et surprenant de la séance) ; à défaut, le titre."""
    im = fond(); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 520), f"BILAN BRVM · {c['date_txt'].upper()}", font=F(B, 34), fill=OR, anchor="mm")
    txt = c.get("accroche_video") or c["titre"]; sc = 1 + .04 * ease(t / T)
    f = F(MB, int(104 * sc)); lines = wrap(d, txt, f, W - 120)
    while len(lines) > 4: f = F(MB, f.size - 8); lines = wrap(d, txt, f, W - 120)
    y = 960 - len(lines) * (f.size + 18) / 2
    for ln in lines:
        d.text((W // 2, y), ln, font=f, fill=IV, anchor="mt"); y += f.size + 18
    d.rounded_rectangle((W // 2 - 70, y + 40, W // 2 + 70, y + 48), 4, fill=OR)
    if t > .6:
        d.text((W // 2, 1440), "La leçon du jour à la fin", font=F(M, 36), fill=GRIS + (int(255 * ease((t - .6) / .4)),), anchor="mm")
    pied(d); return im

def scene_titre(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA"); i = c["indice"]; up = i["var_pct"] >= 0; col = VERT if up else ROUGE
    a = ease(t / .6)
    d.text((W // 2, 360), c["date_txt"], font=F(M, 40), fill=IV + (int(255 * a),), anchor="mm")
    y = 470 - 30 * (1 - a)
    for ln in wrap(d, c["titre"], F(MB, 92), W - 140)[:2]:
        d.text((W // 2, y), ln, font=F(MB, 92), fill=IV + (int(255 * a),), anchor="mt"); y += 108
    k = ease((t - .5) / 1.6)
    d.text((W // 2, 880), "BRVM COMPOSITE", font=F(B, 34), fill=GRIS, anchor="mm")
    d.text((W // 2, 1020), fr(i["niveau"] - i["var_pts"] + i["var_pts"] * k), font=F(MB, 190), fill=IV, anchor="mm")
    if t > 1.2:
        b = ease((t - 1.2) / .5); txt = f"{fr(i['var_pct'], 2, True)} %   {fr(i['var_pts'], 2, True)} pts"
        tw = d.textlength(txt, font=F(B, 58)); x0 = W / 2 - tw / 2
        d.rounded_rectangle((x0 - 90, 1150, x0 + tw + 40, 1250), 50, fill=col + (int(46 * b),))
        tri(d, x0 - 58, 1182, 34, up, col + (int(255 * b),))
        d.text((x0, 1200), txt, font=F(B, 58), fill=col + (int(255 * b),), anchor="lm")
    s = i.get("serie", [])
    if len(s) >= 2 and t > 1.6:
        p = ease((t - 1.6) / 1.2); lo, hi = min(s), max(s); hi = hi if hi > lo else lo + 1
        pts = [(160 + 760 * k_ / (len(s) - 1), 1560 - (v - lo) / (hi - lo) * 220) for k_, v in enumerate(s)]
        n = max(2, int(1 + p * (len(pts) - 1)))
        d.line(pts[:n], fill=IV, width=7, joint="curve")
        if p >= 1: x, y_ = pts[-1]; d.ellipse((x - 14, y_ - 14, x + 14, y_ + 14), fill=col)
        d.text((W // 2, 1610), f"{len(s)} dernières séances", font=F(M, 26), fill=GRIS, anchor="mm")
    pied(d); return im

def scene_largeur(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 400), "COMMENT LE MARCHÉ", font=F(MB, 64), fill=IV, anchor="mm")
    d.text((W // 2, 480), "A VRAIMENT BOUGÉ", font=F(MB, 64), fill=OR, anchor="mm")
    tot = c["hausses"] + c["stables"] + c["baisses"]
    rows = [(c["hausses"], "hausses", VERT, True), (c["stables"], "stables", NEUTRE, None), (c["baisses"], "baisses", ROUGE, False)]
    for j, (n, lab, col, up) in enumerate(rows):
        p = ease((t - .3 - j * .35) / .8); y = 680 + j * 230
        d.text((110, y), lab.upper(), font=F(B, 34), fill=GRIS)
        d.rounded_rectangle((110, y + 60, 970, y + 130), 35, fill=(255, 255, 255, 18))
        w = 860 * n / max(c["hausses"], c["stables"], c["baisses"]) * p
        if w > 70: d.rounded_rectangle((110, y + 60, 110 + w, y + 130), 35, fill=col)
        d.text((970, y + 20), str(round(n * p)), font=F(MB, 56), fill=col, anchor="rm")
    if t > 1.6:
        a = ease((t - 1.6) / .6)
        d.text((W // 2, 1450), f"sur {tot} valeurs cotées", font=F(M, 36), fill=IV + (int(255 * a),), anchor="mm")
        d.text((W // 2, 1520), f"Capitaux échangés : {c['capitaux']}", font=F(B, 38), fill=OR + (int(255 * a),), anchor="mm")
    pied(d); return im

def scene_top(c, t, T, cle, titre, col, up):
    im = fond(); d = ImageDraw.Draw(im, "RGBA")
    tw = d.textlength(titre, font=F(MB, 66)); tri(d, W / 2 - tw / 2 - 64, 410, 44, up, col)
    d.text((W / 2 - tw / 2, 432), titre, font=F(MB, 66), fill=col, anchor="lm")
    for j, r in enumerate(c[cle][:3]):
        p = ease((t - .3 - j * .3) / .6); y = 620 + j * 290; x = 90 + 120 * (1 - p)
        d.rounded_rectangle((x, y, x + 900, y + 240), 36, fill=CARTE + (int(255 * p),), outline=BORD + (int(255 * p),), width=3)
        a = int(255 * p)
        d.text((x + 50, y + 50), r["nom"], font=F(MB, 54), fill=IV + (a,))
        d.text((x + 50, y + 150), r["sym"] + ("  ·  " + r["detail"] if r.get("detail") else ""), font=F(M, 28), fill=GRIS + (a,))
        d.text((x + 850, y + 78), f"{fr(r['var'], 2, True)} %", font=F(MB, 64), fill=col + (a,), anchor="rm")
    pied(d); return im

def scene_lecture(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 420), "LA LECTURE", font=F(B, 40), fill=OR, anchor="mm")
    d.text((W // 2, 480), "CAMPUS BOURSE", font=F(B, 40), fill=OR, anchor="mm")
    L = wrap(d, c["lecture"], F(B, 52), W - 180); y = 620
    for j, ln in enumerate(L[:7]):
        a = ease((t - .2 - j * .18) / .5)
        d.text((W // 2, y + 20 * (1 - a)), ln, font=F(B, 52), fill=IV + (int(255 * a),), anchor="mm"); y += 76
    if t > 1.8:
        a = ease((t - 1.8) / .6); y += 50
        for ln in wrap(d, c["solution"], F(B, 42), W - 200)[:3]:
            d.text((W // 2, y), ln, font=F(B, 42), fill=OR + (int(255 * a),), anchor="mm"); y += 60
    pied(d); return im

def scene_cta(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .6)
    lg = badge(220); im.paste(lg, ((W - lg.width) // 2, 520), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 880), "Comprendre. Analyser.", font=F(MB, 70), fill=IV + (int(255 * a),), anchor="mm")
    d.text((W // 2, 970), "Décider.", font=F(MB, 70), fill=OR + (int(255 * a),), anchor="mm")
    d.text((W // 2, 1310), "Investissez avec méthode. Construisez avec vision.", font=F(B, 32), fill=OR + (int(255 * a),), anchor="mm")
    b = ease((t - .6) / .6); cta = "Commence gratuitement"
    tw = d.textlength(cta, font=F(B, 50)); x0 = W / 2 - tw / 2 - 60
    s = 1 + .03 * math.sin(t * 5) * (t > 1.2)
    d.rounded_rectangle((x0, 1120, x0 + tw + 120, 1240), 60, fill=OR + (int(255 * b),))
    d.text((W / 2, 1180), cta, font=F(B, int(50 * s)), fill=NUIT + (int(255 * b),), anchor="mm")
    pied(d); return im

def encode(frames_fn, T, out, fade_in=True, fade_out=True):
    n = int(T * FPS); tmp = out + ".tmp.mp4"
    vf = []
    if fade_in: vf.append("fade=t=in:st=0:d=0.25")
    if fade_out: vf.append(f"fade=t=out:st={T - 0.25:.2f}:d=0.25")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if vf: cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frames_fn(k / FPS, T).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out)

import re
def insecables(c):  # « 73 053 » ou « 6,24 % » ne doivent jamais être coupés
    for k in ("lecture", "solution", "titre"):
        if c.get(k): c[k] = re.sub(r"(\d) (?=\d)", "\\1\u202f", re.sub(r"(\d) (%|F\b|points)", "\\1\u00a0\\2", c[k]))
    return c

MUSIQUE = True

def main(src, out):
    c = insecables(json.load(open(src, encoding="utf-8"))); tmpd = tempfile.mkdtemp()
    scenes = [(lambda t, T: scene_accroche(c, t, T), 2.2),
              (lambda t, T: scene_titre(c, t, T), 4.5),
              (lambda t, T: scene_largeur(c, t, T), 4.5),
              (lambda t, T: scene_top(c, t, T, "hausses_top", "PLUS FORTES HAUSSES", VERT, True), 4.0),
              (lambda t, T: scene_top(c, t, T, "baisses_top", "PLUS FORTES BAISSES", ROUGE, False), 4.0),
              (lambda t, T: scene_lecture(c, t, T), 6.0),
              (lambda t, T: scene_cta(c, t, T), 3.5)]
    files = []
    for k, (fn, T) in enumerate(scenes):
        f = os.path.join(tmpd, f"s{k}.mp4"); encode(fn, T, f, fade_in=k > 0, fade_out=k < len(scenes) - 1); files.append(f)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if MUSIQUE:   # musique douce originale (outils/musique_douce.py), variante selon le jour
        import datetime, musique_douce
        wav = os.path.join(tmpd, "m.wav"); var = datetime.date.today().toordinal() % len(musique_douce.GRILLES)
        import wave
        with wave.open(wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musique_douce.SR)
            w.writeframes(musique_douce.compose(sum(T for _, T in scenes), var).tobytes())
        tmp2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp2], check=True)
        os.replace(tmp2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out)

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "--images":   # aperçu : images clés
        c = insecables(json.load(open(sys.argv[1], encoding="utf-8")))
        for nom, im in (("accroche", scene_accroche(c, .05, 2.2)), ("titre", scene_titre(c, 4, 5)), ("largeur", scene_largeur(c, 4, 4.5)), ("hausses", scene_top(c, 3.5, 4, "hausses_top", "PLUS FORTES HAUSSES", VERT, True)), ("lecture", scene_lecture(c, 5, 6)), ("cta", scene_cta(c, 3, 3.5))):
            im.convert("RGB").save(f"{sys.argv[2]}_{nom}.jpg", quality=88)
        print("ok")
    else:
        MUSIQUE = "--sans-musique" not in sys.argv
        main(sys.argv[1], sys.argv[2])
