"""Reel « La une du jour » (1080x1920, 30 i/s, ~26 s, thème clair, musique douce originale).

Usage : python3 -I outils/reel_une.py <une.json> <sortie.mp4> [--images <prefixe>] [--sans-musique]
une.json = celui de outils/une_du_jour.py (+ "source" optionnel : ligne affichée en bas de chaque scène) (date_txt, titres[nom, cours, var, v1m, bas, haut, vol, serie]).
Constats uniquement (jamais de prévision). L'accroche est calculée : le titre dont la séance et le mois vont en sens
inverse avec le plus gros écart sur un mois ; à défaut, la plus forte variation de la séance.
Scènes : accroche (visible dès la 1re image) · titre · hausses · baisses · zoom sur le titre de l'accroche · lecture ·
[Thermomètre BRVM si une.json contient "thermo"] · fin.
"""
import json, os, sys, math, subprocess, tempfile, shutil, datetime, wave
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from logo import badge

W, H, FPS = 1080, 1920, 30
def F(n, s):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, n)
        if os.path.exists(p): return ImageFont.truetype(p, s)
B, M, MB = "Poppins-Bold.ttf", "Poppins-Medium.ttf", "Montserrat-Bold.ttf"
FOND, CARTE, BORD = (247, 243, 234), (255, 255, 255), (228, 221, 205)
FORET, OR, GRIS, VERT, ROUGE = (14, 42, 35), (196, 134, 28), (112, 122, 116), (31, 138, 91), (214, 72, 59)
TAG = "Campus Bourse | La référence de l'analyse fondamentale à la BRVM"
NB, NN = " ", " "

def fr(x, d=2, signe=False):
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", NB)
    return (("+" if x > 0 else "−" if x < 0 else "") if signe else ("−" if x < 0 else "")) + s
def pct(x, d=2): return fr(x, d, True) + NN + "%"
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def back(t):  # léger dépassement
    t = max(0.0, min(1.0, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def wrap(d, t, f, mw):
    L, cur = [], ""
    for w in t.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > mw: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return L + [cur]

_BG = None
def fond(entete=True, label="LA UNE DU JOUR"):
    global _BG
    if _BG is None:
        im = Image.new("RGB", (W, H), FOND); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((W - 520, -420, W + 420, 520), fill=(24, 78, 60, 34)); d.ellipse((-360, H - 520, 420, H + 260), fill=OR + (26,))
        lay = lay.filter(ImageFilter.GaussianBlur(60)); im.paste(lay, (0, 0), lay)
        _BG = im
    im = _BG.copy()
    if entete:
        lg = badge(64); im.paste(lg, (56, 64), lg); d = ImageDraw.Draw(im)
        d.text((W - 56, 96), label, font=F(B, 24), fill=OR, anchor="rm")
    return im

SOURCE = None  # ligne source (REGLES_24DEC §1), lue dans une.json["source"], ex. « Source : BRVM, séance du 24/12/2026. »

def mention(d, a=1.0, txt="Constats sur les cours de clôture, pas des prévisions. Pas un conseil en investissement.", ys=H - 104):
    if SOURCE:
        d.text((W // 2, ys), SOURCE, font=F(M, 19), fill=GRIS + (int(255 * a),), anchor="mm")
    d.text((W // 2, H - 70), txt,
           font=F(M, 19), fill=GRIS + (int(255 * a),), anchor="mm")

def carte(im, box, r=28, ombre=True):
    if ombre:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 10, box[2], box[3] + 10), r, fill=(14, 42, 35, 26))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, r, fill=CARTE, outline=BORD, width=2)

def choisir_accroche(c):
    T = c["titres"]
    inv = [t for t in T if (t["var"] > 0) != (t["v1m"] > 0) and abs(t["v1m"]) >= 1]
    t = max(inv, key=lambda t: abs(t["v1m"])) if inv else max(T, key=lambda t: abs(t["var"]))
    return t, bool(inv)

def jour(c): return c["date_txt"].split()[2] if len(c["date_txt"].split()) > 2 else "hier"

# ---------- scènes ----------
def s_accroche(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA"); h, inv = choisir_accroche(c)
    d.rounded_rectangle((W // 2 - 230, 470, W // 2 + 230, 530), 30, fill=FORET)
    d.text((W // 2, 500), "BRVM · LA UNE DU JOUR", font=F(B, 26), fill=OR, anchor="mm")
    d.text((W // 2, 680), h["nom"], font=F(MB, 92), fill=FORET, anchor="mm")
    cv = VERT if h["var"] >= 0 else ROUGE
    d.text((W // 2, 840), pct(h["var"]), font=F(MB, 150), fill=cv, anchor="mm")
    d.text((W // 2, 950), f"à la séance de {jour(c)}", font=F(M, 40), fill=GRIS, anchor="mm")
    if inv:
        a = ease((t - .5) / .5); y = 1120 + 40 * (1 - a); cm = VERT if h["v1m"] >= 0 else ROUGE
        d.text((W // 2, y), "mais", font=F(M, 46), fill=GRIS + (int(255 * a),), anchor="mm")
        d.text((W // 2, y + 120), pct(h["v1m"], 1), font=F(MB, 130), fill=cm + (int(255 * a),), anchor="mm")
        d.text((W // 2, y + 225), "sur un mois", font=F(M, 40), fill=GRIS + (int(255 * a),), anchor="mm")
    mention(d); return im

def s_titre(c, t, T):
    im = fond(False); a = ease(t / .7)
    lg = badge(150); im.paste(lg, ((W - lg.width) // 2, 430 - int(30 * (1 - a))), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 760), "La une", font=F(MB, 140), fill=FORET + (int(255 * a),), anchor="mm")
    d.text((W // 2, 900), "du jour", font=F(MB, 140), fill=OR + (int(255 * a),), anchor="mm")
    b = ease((t - .5) / .8); d.rounded_rectangle((W // 2 - 220 * b, 990, W // 2 + 220 * b, 998), 4, fill=OR)
    d.text((W // 2, 1080), c["date_txt"], font=F(M, 40), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1150), "Les 10 plus fortes variations, en chiffres", font=F(M, 34), fill=GRIS + (int(255 * b),), anchor="mm")
    mention(d); return im

def s_liste(c, t, T, up):
    im = fond(); d = ImageDraw.Draw(im, "RGBA")
    L = sorted([x for x in c["titres"] if (x["var"] >= 0) == up], key=lambda x: -abs(x["var"]))
    col = VERT if up else ROUGE; mx = max(abs(x["var"]) for x in c["titres"]) or 1
    d.text((80, 250), "EN HAUSSE" if up else "EN BAISSE", font=F(MB, 84), fill=col, anchor="lm")
    d.text((80, 330), f"{len(L)} titre{'s' if len(L) > 1 else ''} sur 10 · séance de {jour(c)}", font=F(M, 34), fill=GRIS, anchor="lm")
    y0, rh = 420, min(190, int(1260 / max(1, len(L))))
    for i, x in enumerate(L):
        a = back((t - .15 - i * .22) / .55);
        if a <= 0: continue
        dx = int((1 - min(a, 1)) * 600); y = y0 + i * rh
        carte(im, (60 + dx, y, W - 60 + dx, y + rh - 24), 26); d = ImageDraw.Draw(im, "RGBA")
        d.text((100 + dx, y + 52), x["nom"], font=F(B, 42), fill=FORET, anchor="lm")
        d.text((100 + dx, y + 104), fr(x["cours"], 0) + NN + "F", font=F(M, 30), fill=GRIS, anchor="lm")
        p = ease((t - .35 - i * .22) / .9); bw = int(330 * abs(x["var"]) / mx * p)
        d.rounded_rectangle((560 + dx, y + 64, 560 + dx + 330, y + 92), 14, fill=BORD)
        if bw > 4: d.rounded_rectangle((560 + dx, y + 64, 560 + dx + bw, y + 92), 14, fill=col)
        d.text((W - 100 + dx, y + 30), pct(x["var"] * p), font=F(MB, 40), fill=col, anchor="rt")
    mention(d); return im

def s_zoom(c, t, T):
    im = fond(); h, inv = choisir_accroche(c); d = ImageDraw.Draw(im, "RGBA")
    d.text((80, 250), "ZOOM", font=F(B, 30), fill=OR, anchor="lm")
    d.text((80, 320), h["nom"], font=F(MB, 80), fill=FORET, anchor="lm")
    carte(im, (60, 420, W - 60, 1180), 32); d = ImageDraw.Draw(im, "RGBA")
    d.text((110, 480), "Cours de clôture sur un mois", font=F(B, 30), fill=FORET, anchor="lm")
    s = h["serie"]; lo, hi = min(s), max(s); hi = hi if hi > lo else lo + 1
    x0, x1, y0, y1 = 130, W - 130, 560, 1040
    pts = [(x0 + (x1 - x0) * k / (len(s) - 1), y1 - (v - lo) / (hi - lo) * (y1 - y0)) for k, v in enumerate(s)]
    p = ease(t / 2.4); n = max(2, int(len(pts) * p + .999)); seg = pts[:n]
    cm = VERT if h["v1m"] >= 0 else ROUGE
    d.polygon(seg + [(seg[-1][0], y1 + 20), (seg[0][0], y1 + 20)], fill=cm + (28,))
    d.line(seg, fill=cm, width=7, joint="curve")
    xe, ye = seg[-1]; d.ellipse((xe - 13, ye - 13, xe + 13, ye + 13), fill=cm, outline=CARTE, width=4)
    fs = F(M, 26)
    d.text((x0, y0 - 18), f"plus haut {fr(hi, 0)}", font=fs, fill=GRIS, anchor="ls")
    d.text((x0, y1 + 60), f"plus bas {fr(lo, 0)}", font=fs, fill=GRIS, anchor="ls")
    a = ease((t - 1.6) / .6)
    for k, (lab, v, cc) in enumerate((("Séance", pct(h["var"]), VERT if h["var"] >= 0 else ROUGE), ("1 mois", pct(h["v1m"], 1), cm))):
        bx = 60 + k * 490; by = 1230
        carte(im, (bx + 10, by, bx + 470, by + 190), 28); d = ImageDraw.Draw(im, "RGBA")
        d.text((bx + 240, by + 58), lab, font=F(M, 32), fill=GRIS + (int(255 * a),), anchor="mm")
        d.text((bx + 240, by + 128), v, font=F(MB, 64), fill=cc + (int(255 * a),), anchor="mm")
    mention(d); return im

def s_lecture(c, t, T):
    im = fond(); d = ImageDraw.Draw(im, "RGBA"); Tt = c["titres"]
    neg = sum(1 for x in Tt if x["v1m"] < 0); pos = len(Tt) - neg
    k = neg if neg >= pos else pos; mot = "en baisse" if neg >= pos else "en hausse"
    d.text((W // 2, 280), "SUR UN MOIS", font=F(B, 32), fill=OR, anchor="mm")
    v = int(round(k * ease(t / 1.2)))
    d.text((W // 2, 420), f"{v} sur {len(Tt)}", font=F(MB, 150), fill=ROUGE if mot == "en baisse" else VERT, anchor="mm")
    d.text((W // 2, 540), f"restent {mot}", font=F(MB, 56), fill=FORET, anchor="mm")
    for i, x in enumerate(Tt):
        a = ease((t - .6 - i * .08) / .4)
        if a <= 0: continue
        cx = 90 + (i % 2) * 460; cy = 650 + (i // 2) * 128
        cc = VERT if x["v1m"] >= 0 else ROUGE
        d.rounded_rectangle((cx, cy, cx + 440, cy + 104), 22, fill=CARTE + (int(255 * a),), outline=BORD + (int(255 * a),), width=2)
        d.text((cx + 26, cy + 52), x["nom"], font=F(B, 28), fill=FORET + (int(255 * a),), anchor="lm")
        d.text((cx + 414, cy + 52), pct(x["v1m"], 1), font=F(B, 28), fill=cc + (int(255 * a),), anchor="rm")
    b = ease((t - 2.2) / .6)
    d.text((W // 2, 1370), "Une séance ne fait pas une tendance.", font=F(MB, 50), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1440), "Pour juger une société, il faut aussi ses comptes.", font=F(M, 36), fill=GRIS + (int(255 * b),), anchor="mm")
    mention(d); return im

def s_fin(c, t, T):
    im = fond(False); a = ease(t / .6)
    lg = badge(200); im.paste(lg, ((W - lg.width) // 2, 420), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 760), "Chaque matin à 9h", font=F(M, 46), fill=GRIS + (int(255 * a),), anchor="mm")
    d.text((W // 2, 850), "La une du jour", font=F(MB, 84), fill=FORET + (int(255 * a),), anchor="mm")
    b = ease((t - .5) / .6); cta = essai.cta(); fb = F(B, 50); tw = d.textlength(cta, font=fb)
    s = 1 + .025 * math.sin(t * 5) * (t > 1.1)
    w2 = (tw + 140) * s / 2
    d.rounded_rectangle((W / 2 - w2, 1000, W / 2 + w2, 1120), 60, fill=FORET + (int(255 * b),))
    d.text((W / 2, 1060), cta, font=F(B, int(50 * s)), fill=OR + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1210), "campusbourse.com", font=F(MB, 54), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, H - 150), "Investissez avec méthode. Construisez avec vision.", font=F(B, 30), fill=OR, anchor="mm")
    d.text((W // 2, H - 110), TAG, font=F(B, 22), fill=FORET, anchor="mm")
    mention(d, ys=H - 200); return im

def s_thermo(c, t, T):
    """Scène « Le Thermomètre BRVM » (si une.json contient "thermo", calculé par outils/thermometre.py --calcul)."""
    import math
    from thermometre import couleur, zone
    th = c["thermo"]; im = fond(); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 300), "LE THERMOMÈTRE BRVM", font=F(B, 34), fill=OR, anchor="mm")
    d.text((W // 2, 360), "L'ampleur du mouvement de la cote", font=F(M, 34), fill=GRIS, anchor="mm")
    cx, cy, R, ep = W // 2, 820, 360, 56
    for k in range(181): d.pieslice((cx - R, cy - R, cx + R, cy + R), 180 + k, 180 + k + 1.3, fill=couleur(k / 180 * 100))
    d.ellipse((cx - R + ep, cy - R + ep, cx + R - ep, cy + R - ep), fill=FOND); d.rectangle((cx - R - 2, cy + 1, cx + R + 2, cy + 50), fill=FOND)
    sc = th["score"] * ease(t / 1.6); a = math.radians(180 + sc * 1.8); perp = a + math.pi / 2
    tip = (cx + (R - ep - 24) * math.cos(a), cy + (R - ep - 24) * math.sin(a))
    d.polygon([tip, (cx + 16 * math.cos(perp), cy + 16 * math.sin(perp)), (cx - 16 * math.cos(perp), cy - 16 * math.sin(perp))], fill=FORET)
    d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=FORET)
    d.text((cx, cy + 120), f"{int(round(sc))}/100", font=F(MB, 120), fill=FORET, anchor="mm")
    b = ease((t - 1.6) / .5); lab, col = zone(th["score"])
    d.rounded_rectangle((cx - 140, cy + 200, cx + 140, cy + 276), 38, fill=col + (int(255 * b),))
    d.text((cx, cy + 238), lab, font=F(B, 44), fill=CARTE + (int(255 * b),), anchor="mm")
    d.text((cx, cy + 360), f"{th['n_above']} sociétés sur {th['n']} au-dessus de leur moyenne du mois", font=F(M, 32), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((cx, cy + 410), f"{th['hausses']} hausses · {th['baisses']} baisses · {th['nh']} plus hauts · {th['nl']} plus bas du mois", font=F(M, 28), fill=GRIS + (int(255 * b),), anchor="mm")
    mention(d); return im

SCENES = [(s_accroche, 2.6), (s_titre, 2.6), (lambda c, t, T: s_liste(c, t, T, True), 4.6),
          (lambda c, t, T: s_liste(c, t, T, False), 4.0), (s_zoom, 4.4), (s_lecture, 4.4), (s_fin, 3.4)]

def encode(fn, T, out, fin, fout):
    n = int(T * FPS); vf = []
    if fin: vf.append("fade=t=in:st=0:d=0.25:color=0xF7F3EA")
    if fout: vf.append(f"fade=t=out:st={T - .25:.2f}:d=0.25:color=0xF7F3EA")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if vf: cmd += ["-vf", ",".join(vf)]
    tmp = out + ".tmp.mp4"; cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(fn(k / FPS, T).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out)

def scenes(c):
    L = list(SCENES)
    if c.get("thermo"): L.insert(len(L) - 1, (s_thermo, 3.6))
    return L

def main(src, out, musique=True):
    global SOURCE
    c = json.load(open(src, encoding="utf-8")); SOURCE = c.get("source"); c["titres"] = c["titres"][:10]; tmpd = tempfile.mkdtemp(); files = []
    SC = scenes(c)
    for k, (f, T) in enumerate(SC):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(SC) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files))
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); var = None
        with wave.open(wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musique_douce.SR)
            w.writeframes(musique_douce.piste(sum(T for _, T in SC), "une").tobytes())
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out)

if __name__ == "__main__":
    a = sys.argv
    if "--images" in a:
        c = json.load(open(a[1], encoding="utf-8")); SOURCE = c.get("source"); pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(scenes(c)): f(c, T - .05 if k else .02, T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok")
    else:
        main(a[1], a[2], "--sans-musique" not in a)
