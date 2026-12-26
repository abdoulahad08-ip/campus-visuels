"""Reel « La démo » : montage pro sur les VRAIS écrans du site (captures Premium), 1080x1920, 30 i/s, thème sombre, logo officiel.

Usage : python3 -I outils/reel_demo.py demo.json sortie.mp4 [--clair] [--images prefixe] [--sans-musique]
(--clair ou "theme": "clair" : fond ivoire, logo couleur ; les écrans du site restent sombres, en contraste)
demo.json :
  accroche   : [2 à 4 lignes]                      (scène 1, la 1re ligne est visible dès la 1re image)
  etapes     : [{ "image": chemin, "crop": [x0,y0,x1,y1] (zone montrée, jamais une zone interdite),
                  "focus": [x0,y0,x1,y1] (zoom + cadre or), "titre": "…", "texte": "…", "rouge": bool }]
  retenir    : « Ce qu'il faut retenir » (1 phrase)
  cta_fin    : [ligne 1, ligne 2]
  source     : « Source : écrans Campus Bourse, données au JJ/MM/AAAA. »
  mention    : (facultatif) remplace la mention par défaut
Règles : CATALOGUE.md des captures (zones à masquer) et REGLES_24DEC.md. Le crop sert à exclure décisions, prix sécurisés,
montants personnels et performances depuis le 1er janvier quand le format n'est pas « La méthode en action ».
"""
import json, os, sys, math, subprocess, tempfile, shutil, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import essai
from reel_une import F, B, M, MB, OR, VERT, ROUGE, wrap, ease, back, TAG
from logo import negatif, badge
from reel_une import FORET as _FORET, GRIS as _GRIS
CLAIR = False

W, H, FPS = 1080, 1920, 30
BG, BG2 = (10, 20, 17), (18, 36, 30)
BLANC, PALE = (242, 238, 228), (160, 176, 168)
OR2 = (230, 170, 60)
DX0, DY0, DW, DH = 40, 640, 1000, 760          # zone écran
MENT = "Écrans réels du site. Pas un conseil en investissement."

def A(a): return int(255 * max(0, min(1, a)))

_BGI = None
def fond():
    global _BGI
    if _BGI is None:
        y = np.linspace(0, 1, H)[:, None, None]
        b1, b2 = ((247, 243, 234), (238, 232, 218)) if CLAIR else (BG, BG2)
        im = (np.array(b1) * (1 - y) + np.array(b2) * y).astype(np.uint8) * np.ones((1, W, 1), np.uint8)
        im = Image.fromarray(im); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((W - 560, -380, W + 380, 520), fill=(24, 78, 60, 40) if CLAIR else (40, 120, 90, 70)); d.ellipse((-420, H - 560, 420, H + 300), fill=OR + (40,))
        lay = lay.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(22)).resize((W, H)); im.paste(lay, (0, 0), lay)
        _BGI = im
    return _BGI.copy()

LOGO = None
def entete(im, prog):
    global LOGO
    if LOGO is None: LOGO = badge(84, "h") if CLAIR else negatif(74, devise=False)
    im.paste(LOGO, ((W - LOGO.width) // 2, 86 if CLAIR else 96), LOGO)
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle((60, 52, W - 60, 60), 4, fill=(14, 42, 35, 30) if CLAIR else (255, 255, 255, 30))
    d.rounded_rectangle((60, 52, 60 + max(8, (W - 120) * prog), 60), 4, fill=OR2 + (255,))

def pied(d, c):
    d.text((W // 2, H - 150), c.get("source", ""), font=F(M, 24), fill=PALE + (220,), anchor="mm")
    d.text((W // 2, H - 108), c.get("mention", MENT), font=F(M, 24), fill=PALE + (220,), anchor="mm")

def lignes(d, x, y, L, f, col, a_list, gap=1.2, anchor="mm"):
    for k, l in enumerate(L):
        d.text((x, y + k * f.size * gap), l, font=f, fill=col + (A(a_list[k] if isinstance(a_list, list) else a_list),), anchor=anchor)

# ---------- écran animé ----------
_SRC = {}
def source(e):
    k = (e["image"], tuple(e.get("crop") or ()))
    if k not in _SRC:
        im = cv2.cvtColor(cv2.imread(e["image"]), cv2.COLOR_BGR2RGB)
        x0, y0, x1, y1 = e.get("crop") or (0, 0, im.shape[1], im.shape[0])
        _SRC[k] = np.ascontiguousarray(im[y0:y1, x0:x1])
    return _SRC[k]

def vue(e, z):
    """Rectangle vu (cx, cy, largeur) : z=0 tout l'écran, z=1 le focus."""
    s = source(e); h, w = s.shape[:2]; r = DW / DH
    w0 = max(w * 1.04, h * 1.04 * r); c0 = (w / 2, h / 2)
    cx0, cy0 = (e["crop"][0], e["crop"][1]) if e.get("crop") else (0, 0)
    fx0, fy0, fx1, fy1 = [v - o for v, o in zip(e["focus"], (cx0, cy0, cx0, cy0))]
    w1 = max((fx1 - fx0) * 1.18, (fy1 - fy0) * 1.18 * r); w1 = min(w1, w0); c1 = ((fx0 + fx1) / 2, (fy0 + fy1) / 2)
    zz = ease(z)
    return c0[0] + (c1[0] - c0[0]) * zz, c0[1] + (c1[1] - c0[1]) * zz, w0 * (w1 / w0) ** zz, (fx0, fy0, fx1, fy1)

_MASK = None
def ecran(im, e, z, a, dy, hl, rouge):
    global _MASK
    s = source(e); cx, cy, vw, fr = vue(e, z); k = DW / vw
    Mx = np.float32([[k, 0, DW / 2 - cx * k], [0, k, DH / 2 - cy * k]])
    out = cv2.warpAffine(s, Mx, (DW, DH), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderValue=(14, 22, 19))
    pic = Image.fromarray(out)
    if _MASK is None:
        _MASK = Image.new("L", (DW, DH), 0); ImageDraw.Draw(_MASK).rounded_rectangle((0, 0, DW - 1, DH - 1), 34, fill=255)
    y = int(DY0 + dy)
    sh = Image.new("RGBA", (DW + 80, DH + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, DW + 40, DH + 40), 40, fill=(0, 0, 0, int(150 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); im.paste(sh, (DX0 - 40, y - 40), sh)
    m = _MASK.point(lambda v: int(v * max(0, min(1, a)))); im.paste(pic, (DX0, y), m)
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle((DX0, y, DX0 + DW, y + DH), 34, outline=(255, 255, 255, int(40 * a)), width=2)
    if hl > 0:  # cadre or (ou rouge) qui se trace autour du focus
        X0, Y0 = DX0 + DW / 2 + (fr[0] - cx) * k, y + DH / 2 + (fr[1] - cy) * k
        X1, Y1 = DX0 + DW / 2 + (fr[2] - cx) * k, y + DH / 2 + (fr[3] - cy) * k
        X0, Y0, X1, Y1 = X0 - 14, Y0 - 12, X1 + 14, Y1 + 12
        col = (ROUGE if rouge else OR2); p = ease(hl); per = 2 * ((X1 - X0) + (Y1 - Y0)); L = per * p
        segs = [((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))]
        for (ax, ay), (bx, by) in segs:
            ln = math.hypot(bx - ax, by - ay)
            if L <= 0: break
            q = min(1, L / ln); d.line((ax, ay, ax + (bx - ax) * q, ay + (by - ay) * q), fill=col + (255,), width=7); L -= ln
        if p >= 1:
            g = 0.5 + 0.5 * math.sin(hl * 6)
            d.rounded_rectangle((X0 - 8, Y0 - 8, X1 + 8, Y1 + 8), 10, outline=col + (int(70 * g),), width=6)

# ---------- scènes ----------
def s_accroche(c, t, T, prog):
    im = fond(); entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA")
    L = c["accroche"]; f = F(B, 78)
    while max(d.textlength(l, font=f) for l in L) > W - 130: f = F(B, f.size - 2)
    y0 = 760 - (len(L) - 1) * f.size * .62
    for k, l in enumerate(L):
        a = 1 if k == 0 else ease((t - .35 - .55 * k) / .45); col = OR2 if k == len(L) - 1 else BLANC
        dy = 0 if k == 0 else 30 * (1 - a)
        d.text((W // 2, y0 + k * f.size * 1.25 + dy), l, font=f, fill=col + (A(a),), anchor="mm")
    e = c["etapes"][0]; a = ease((t - .9) / .8) * .9
    if a > 0: ecran(im, e, .75, a, 330 + 60 * (1 - a), 0, False)
    pied(ImageDraw.Draw(im, "RGBA"), c); return im

def s_etape(c, i, t, T, prog):
    e = c["etapes"][i]; im = fond(); entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA")
    n = len(c["etapes"]); a0 = ease(t / .45)
    d.text((W // 2, 262), f"{i + 1} / {n}", font=F(B, 30), fill=OR2 + (A(a0),), anchor="mm")
    f = F(B, 58); Lt = wrap(d, e["titre"], f, W - 120)
    while len(Lt) > 3: f = F(B, f.size - 4); Lt = wrap(d, e["titre"], f, W - 120)
    lignes(d, W // 2, 330 + (2 - len(Lt)) * f.size * .55, Lt, f, BLANC, a0)
    a = ease(t / .6); z = min(1, max(0, (t - 1.0) / 1.9)); hl = max(0, (t - 2.6) / .9)
    ecran(im, e, z, a, 50 * (1 - back(t / .6)), hl, e.get("rouge", False))
    d = ImageDraw.Draw(im, "RGBA"); at = ease((t - 2.4) / .6); tx = re.sub(r"(\d) (%|F|FCFA)", "\\1\u00a0\\2", e["texte"])
    ft = F(M, 40); Lx = wrap(d, tx, ft, W - 130)
    while len(Lx) > 3: ft = F(M, ft.size - 3); Lx = wrap(d, tx, ft, W - 130)
    lignes(d, W // 2, DY0 + DH + 95 + 18 * (1 - at), Lx, ft, BLANC, at)
    pied(d, c); return im

def s_retenir(c, t, T, prog):
    im = fond(); entete(im, prog(t)); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .5)
    d.text((W // 2, 640), "À RETENIR", font=F(B, 34), fill=OR2 + (A(a),), anchor="mm")
    d.line((W // 2 - 60, 690, W // 2 + 60, 690), fill=OR2 + (A(a),), width=4)
    f = F(B, 66); L = wrap(d, c["retenir"], f, W - 140)
    while len(L) > 5: f = F(B, f.size - 4); L = wrap(d, c["retenir"], f, W - 140)
    lignes(d, W // 2, 820, L, f, BLANC, [ease((t - .3 - .25 * k) / .5) for k in range(len(L))], 1.3)
    pied(d, c); return im

def s_fin(c, t, T, prog):
    im = fond(); entete(im, 1.0); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .5)
    lg = badge(190, "hd") if CLAIR else negatif(150, devise=True); lay = Image.new("RGBA", lg.size); lay.paste(lg, (0, 0))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); im.paste(lay, ((W - lg.width) // 2, 560), lay); d = ImageDraw.Draw(im, "RGBA")
    l1, l2 = c.get("cta_fin", ["Arrête de deviner.", "Vois ce que les chiffres disent."])
    g1, g2 = F(M, 44), F(MB, 54)
    while d.textlength(l1, font=g1) > W - 130: g1 = F(M, g1.size - 2)
    while d.textlength(l2, font=g2) > W - 130: g2 = F(MB, g2.size - 2)
    d.text((W // 2, 860), l1, font=g1, fill=PALE + (A(a),), anchor="mm")
    d.text((W // 2, 935), l2, font=g2, fill=BLANC + (A(a),), anchor="mm")
    b = ease((t - .5) / .6); cta = essai.cta(); s = 1 + .03 * math.sin(t * 5) * (t > 1.1)
    fb = F(B, int(52 * s)); tw = d.textlength(cta, font=fb); yb = 1060
    d.rounded_rectangle((W / 2 - tw / 2 - 70, yb, W / 2 + tw / 2 + 70, yb + 124), 62, fill=OR2 + (A(b),))
    d.text((W / 2, yb + 62), cta, font=fb, fill=BG + (A(b),), anchor="mm")
    d.text((W // 2, yb + 210), "campusbourse.com", font=F(MB, 56), fill=BLANC + (A(b),), anchor="mm")
    d.text((W // 2, H - 200), TAG, font=F(B, 24), fill=PALE + (230,), anchor="mm")
    pied(d, c); return im

def scenes(c):
    S = [(s_accroche, 1.6 + .55 * len(c["accroche"]) + 1.0)]
    for i in range(len(c["etapes"])): S.append((lambda c, t, T, p, i=i: s_etape(c, i, t, T, p), 5.6))
    if c.get("retenir"): S.append((s_retenir, 3.6))
    S.append((s_fin, 3.4)); return S

INTERDITS = ["achetez", "vendez", "aubaine", "bonne affaire", "va monter", "va baisser", "garanti", "temps réel", "score de conviction",
             "accès pro", "devenir riche", "liberté financière", "5 exercices"]
def verifier(c):
    txt = json.dumps({k: v for k, v in c.items() if k not in ("etapes",)}, ensure_ascii=False).lower() + " " + " ".join(
        (e["titre"] + " " + e["texte"]).lower() for e in c["etapes"])
    for m in INTERDITS: assert m not in txt, f"mot interdit : {m}"
    assert c.get("source"), "ligne source obligatoire (REGLES_24DEC §1)"

def encode(fn, T, out, fin, fout):
    n = int(T * FPS); vf = []
    if fin: vf.append("fade=t=in:st=0:d=0.2:color=0x0A1411")
    if fout: vf.append(f"fade=t=out:st={T - .2:.2f}:d=0.2:color=0x0A1411")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if vf: cmd += ["-vf", ",".join(vf)]
    tmp = out + ".tmp.mp4"; cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(fn(k / FPS, T).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out)

def reel(c, out, musique=True):
    S = scenes(c); tot = sum(T for _, T in S); tmpd = tempfile.mkdtemp(); files = []; t0 = 0
    for k, (f, T) in enumerate(S):
        prog = (lambda t, t0=t0: (t0 + t) / tot)
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f, prog=prog: f(c, t, TT, prog), T, o, k > 0, k < len(S) - 1); files.append(o); t0 += T
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); musique_douce.ecrire(wav, musique_douce.piste(tot, "demo-" + os.path.basename(out)))
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok reel", out, round(tot, 1), "s")

def images(c, pre):
    S = scenes(c); tot = sum(T for _, T in S); t0 = 0
    for k, (f, T) in enumerate(S):
        f(c, T * .8, T, lambda t, t0=t0: (t0 + t) / tot).convert("RGB").save(f"{pre}_{k}.jpg", quality=90); t0 += T
    print("ok images")

if __name__ == "__main__":
    a = sys.argv[1:]; c = json.load(open(a[0], encoding="utf-8")); verifier(c)
    if "--clair" in a or c.get("theme") == "clair":
        CLAIR = True; BLANC, PALE, OR2, BG = _FORET, _GRIS, OR, (247, 243, 234)
    base = os.path.dirname(os.path.abspath(a[0]))
    for e in c["etapes"]:
        if not os.path.isabs(e["image"]): e["image"] = os.path.normpath(os.path.join(base, e["image"]))
    if "--images" in a: images(c, a[a.index("--images") + 1])
    else: reel(c, a[1], "--sans-musique" not in a)
