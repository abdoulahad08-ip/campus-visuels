"""Reel « La carte de la cote » (1080x1920, 30 i/s, ~23 s, thème clair, musique douce originale).

Usage : python3 -I outils/reel_carte.py <donnees.json> <sortie.mp4> [--noms noms.json] [--images <prefixe>] [--sans-musique]\n        python3 -I outils/reel_carte.py <donnees.json> - --noms noms.json --carrousel <prefixe>   (3 images 1080x1350 : <prefixe>_1/2/3.jpg)
donnees.json = celui du bilan (campus-bourse/bilan/<séance>/donnees.json : date, titres[sym, var, valeur, close],
hausses, baisses, stables, valeur_transactions_fcfa). noms.json (facultatif) = {"SYM": "Nom court"} pour les
étiquettes des plus grosses cases et des extrêmes ; sans nom, le symbole officiel est affiché.
Constats uniquement (jamais de prévision, jamais de statut ni de score de société).
Scènes : accroche · la carte (tous les titres, triés par variation) · où sont allés les capitaux (cases
proportionnelles à la valeur échangée) · les extrêmes · fin.
"""
import json, os, sys, math, subprocess, tempfile, shutil, datetime, wave
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import (W, H, FPS, F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG,
                      fr, pct, ease, back, fond, mention, encode)
from logo import badge

LABEL = "LA CARTE DE LA COTE"
NEUTRE = (226, 220, 206)
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

def mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def couleur(v):
    """Couleur d'une case selon la variation (pleine intensité à ±5 %)."""
    if abs(v) < 1e-9: return NEUTRE, 0.0
    k = min(abs(v) / 5, 1) ** .7
    return mix((214, 234, 220) if v > 0 else (244, 214, 208), VERT if v > 0 else ROUGE, k), k

def date_txt(iso):
    d = datetime.date.fromisoformat(iso); return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]}"

def md(x):  # FCFA -> « 1,08 Md F » / « 151 M F »
    return (fr(x / 1e9, 2) + " Md F") if x >= 1e9 else (fr(x / 1e6, 0) + " M F")

def nom(c, s): return c["noms"].get(s, s)

# ---------- treemap (squarified) ----------
def squarify(vals, x, y, w, h):
    out, vals = [], list(vals); tot = sum(v for _, v in vals)
    def worst(row, side, scale):
        s = sum(v for _, v in row) * scale; mx = max(v for _, v in row) * scale; mn = min(v for _, v in row) * scale
        return max(side * side * mx / (s * s), s * s / (side * side * mn))
    while vals:
        scale = w * h / sum(v for _, v in vals); side = min(w, h); row = [vals.pop(0)]
        while vals and worst(row + [vals[0]], side, scale) <= worst(row, side, scale): row.append(vals.pop(0))
        s = sum(v for _, v in row) * scale
        if w >= h:
            cw = s / h; yy = y
            for k, v in row: hh = v * scale / cw; out.append((k, x, yy, cw, hh)); yy += hh
            x += cw; w -= cw
        else:
            ch = s / w; xx = x
            for k, v in row: ww = v * scale / ch; out.append((k, xx, y, ww, ch)); xx += ww
            y += ch; h -= ch
    return out

# ---------- scènes ----------
def s_accroche(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((W // 2 - 250, 440, W // 2 + 250, 500), 30, fill=FORET)
    d.text((W // 2, 470), "BRVM · " + LABEL, font=F(B, 26), fill=OR, anchor="mm")
    d.text((W // 2, 660), f"{c['n']} titres.", font=F(MB, 130), fill=FORET, anchor="mm")
    d.text((W // 2, 800), "Une seule image.", font=F(MB, 96), fill=OR, anchor="mm")
    d.text((W // 2, 900), f"La séance du {c['date']}", font=F(M, 40), fill=GRIS, anchor="mm")
    a = ease((t - .5) / .6); y = 1080 + 30 * (1 - a); al = int(255 * a)
    if a <= 0: mention(d); return im
    for k, (n, lab, col) in enumerate([(c["hausses"], "hausses", VERT), (c["stables"], "stables", GRIS), (c["baisses"], "baisses", ROUGE)]):
        x = W // 2 + (k - 1) * 300
        d.text((x, y), str(n), font=F(MB, 110), fill=col + (al,), anchor="mm")
        d.text((x, y + 90), lab, font=F(M, 36), fill=GRIS + (al,), anchor="mm")
    mention(d); return im

GX0, GY0, COLS, TW, TH, GAP = 60, 330, 6, 150, 138, 10
def s_carte(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 230), f"La cote du {c['date']}", font=F(MB, 48), fill=FORET, anchor="mm")
    d.text((W // 2, 285), "Chaque case = une société cotée · de la plus forte hausse à la plus forte baisse", font=F(M, 24), fill=GRIS, anchor="mm")
    L = c["tri"]; n = len(L); rows = math.ceil(n / COLS)
    th = min(TH, (1520 - GY0) // rows - GAP)
    for i, s in enumerate(L):
        r, q = divmod(i, COLS); a = back((t - .05 * i) / .45)
        if a <= 0: continue
        cx = GX0 + q * (TW + GAP) + TW / 2; cy = GY0 + r * (th + GAP) + th / 2
        w2, h2 = TW / 2 * a, th / 2 * a; col, k = couleur(s["var"])
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), 16, fill=col)
        if a > .8:
            tc = CARTE if k > .45 else FORET
            d.text((cx, cy - th * .14), s["sym"], font=F(B, 30), fill=tc, anchor="mm")
            d.text((cx, cy + th * .2), pct(s["var"]), font=F(M, 26), fill=tc, anchor="mm")
    b = ease((t - (.05 * n + .3)) / .5); al = int(255 * b); y = GY0 + rows * (th + GAP) + 40
    x0, x1 = 160, W - 160
    if b <= 0: mention(d); return im
    for k in range(101):
        v = -5 + k / 10; col, _ = couleur(v); xx = x0 + (x1 - x0) * k / 100
        d.rectangle((xx, y, xx + (x1 - x0) / 100 + 1, y + 18), fill=col + (al,))
    d.text((x0, y + 50), "−5 %", font=F(M, 26), fill=ROUGE + (al,), anchor="mm")
    d.text((W // 2, y + 50), "0", font=F(M, 26), fill=GRIS + (al,), anchor="mm")
    d.text((x1, y + 50), "+5 %", font=F(M, 26), fill=VERT + (al,), anchor="mm")
    mention(d); return im

TX0, TY0, TX1, TY1 = 60, 520, W - 60, 1560
def s_argent(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 260), "Où sont allés les capitaux ?", font=F(MB, 56), fill=FORET, anchor="mm")
    d.text((W // 2, 345), f"{md(c['capitaux'])} échangés le {c['date']}", font=F(M, 34), fill=GRIS, anchor="mm")
    d.text((W // 2, 400), "Taille de la case = montant échangé · couleur = variation", font=F(M, 26), fill=GRIS, anchor="mm")
    a = ease(t / 1.2)
    for s, x, y, w, h in c["tree"]:
        cx, cy = x + w / 2, y + h / 2; w2, h2 = max(w / 2 * a - 4, 1), max(h / 2 * a - 4, 1)
        col, k = couleur(s["var"])
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), 12 if min(w, h) > 60 else 4, fill=col)
        if a > .9 and w > 150 and h > 110:
            tc = CARTE if k > .45 else FORET; big = w > 300 and h > 220
            d.text((cx, cy - (46 if big else 30)), nom(c, s["sym"]) if big else s["sym"], font=F(B, 40 if big else 28), fill=tc, anchor="mm")
            d.text((cx, cy + (8 if big else 4)), md(s["valeur"]), font=F(MB, 52 if big else 30), fill=tc, anchor="mm")
            d.text((cx, cy + (62 if big else 36)), pct(s["var"]), font=F(M, 32 if big else 24), fill=tc, anchor="mm")
    b = ease((t - 1.8) / .5); al = int(255 * b)
    if b > 0:
        d.rounded_rectangle((90, 1610, W - 90, 1730), 30, fill=FORET + (al,))
        d.text((W // 2, 1670), f"{c['top_n']} titres = {fr(c['top_part'], 0)} % des capitaux de la séance", font=F(B, 38), fill=OR + (al,), anchor="mm")
    mention(d); return im

def s_extremes(c, t, T):
    im = fond(label=LABEL); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 330), "Les deux extrémités de la carte", font=F(MB, 52), fill=FORET, anchor="mm")
    for k, (s, lab) in enumerate([(c["tri"][0], "Plus forte hausse"), (c["tri"][-1], "Plus forte baisse")]):
        a = back((t - .25 * k) / .5); y0 = 470 + k * 420; col, _ = couleur(s["var"])
        if a <= 0: continue
        cx = W // 2; w2 = 440 * a
        d.rounded_rectangle((cx - w2, y0, cx + w2, y0 + 360), 34, fill=col)
        if a > .8:
            d.text((cx, y0 + 70), lab.upper(), font=F(B, 30), fill=CARTE, anchor="mm")
            d.text((cx, y0 + 160), nom(c, s["sym"]), font=F(MB, 64), fill=CARTE, anchor="mm")
            d.text((cx, y0 + 270), pct(s["var"]), font=F(MB, 110), fill=CARTE, anchor="mm")
    b = ease((t - 1.2) / .6); al = int(255 * b)
    if b <= 0: mention(d); return im
    d.text((W // 2, 1400), "Une séance ne fait pas une tendance.", font=F(MB, 50), fill=FORET + (al,), anchor="mm")
    d.text((W // 2, 1470), "Pour juger une société, il faut aussi ses comptes.", font=F(M, 36), fill=GRIS + (al,), anchor="mm")
    mention(d); return im

def s_fin(c, t, T):
    im = fond(False); a = ease(t / .6)
    lg = badge(200); im.paste(lg, ((W - lg.width) // 2, 420), lg); d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 760), "Toute la cote, en une image", font=F(M, 46), fill=GRIS + (int(255 * a),), anchor="mm")
    d.text((W // 2, 850), "La carte de la cote", font=F(MB, 80), fill=FORET + (int(255 * a),), anchor="mm")
    b = ease((t - .5) / .6); cta = essai.cta(); tw = d.textlength(cta, font=F(B, 50))
    s = 1 + .025 * math.sin(t * 5) * (t > 1.1); w2 = (tw + 140) * s / 2
    d.rounded_rectangle((W / 2 - w2, 1000, W / 2 + w2, 1120), 60, fill=FORET + (int(255 * b),))
    d.text((W / 2, 1060), cta, font=F(B, int(50 * s)), fill=OR + (int(255 * b),), anchor="mm")
    d.text((W // 2, 1210), "campusbourse.com", font=F(MB, 54), fill=FORET + (int(255 * b),), anchor="mm")
    d.text((W // 2, H - 150), "Investissez avec méthode. Construisez avec vision.", font=F(B, 30), fill=OR, anchor="mm")
    d.text((W // 2, H - 110), TAG, font=F(B, 22), fill=FORET, anchor="mm")
    mention(d); return im

def preparer(src, noms=None):
    D = json.load(open(src, encoding="utf-8")); T = D["titres"]
    tri = sorted(T, key=lambda s: (-s["var"], -s["valeur"], s["sym"]))
    ech = sorted([s for s in T if s["valeur"] > 0], key=lambda s: -s["valeur"]); tot = sum(s["valeur"] for s in ech)
    part, n = 0, 0
    for s in ech:
        part += s["valeur"]; n += 1
        if n >= 3 and part / tot >= .5: break
    assert abs(tot - D["valeur_transactions_fcfa"]) / D["valeur_transactions_fcfa"] < .01, "somme des valeurs ≠ total de la séance"
    assert (D["hausses"], D["baisses"], D["stables"]) == (sum(s["var"] > 0 for s in T), sum(s["var"] < 0 for s in T), sum(s["var"] == 0 for s in T))
    tree = squarify([(s, s["valeur"]) for s in ech], TX0, TY0, TX1 - TX0, TY1 - TY0)
    return {"date": date_txt(D["date"]), "n": len(T), "hausses": D["hausses"], "baisses": D["baisses"], "stables": D["stables"],
            "tri": tri, "tree": tree, "capitaux": D["valeur_transactions_fcfa"], "top_n": n, "top_part": 100 * part / D["valeur_transactions_fcfa"],
            "noms": noms or {}}

SCENES = [(s_accroche, 2.6), (s_carte, 6.4), (s_argent, 5.4), (s_extremes, 3.8), (s_fin, 3.4)]

def main(c, out, musique=True):
    tmpd = tempfile.mkdtemp(); files = []
    for k, (f, T) in enumerate(SCENES):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(SCENES) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); var = None
        with wave.open(wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musique_douce.SR)
            w.writeframes(musique_douce.piste(sum(T for _, T in SCENES), "carte").tobytes())
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok", out)

# ---- CARROUSEL 3 IMAGES (1080x1350, 4:5) — validé le 16/12/2026 : la carte part en carrousel de 3 images max ----
HC = 1350
def _bande(c, f, T, y0, y1):
    """Contenu d'une scène (sans fond) entre y0 et y1, avec un masque de ce qui diffère du fond vierge."""
    from PIL import ImageChops, ImageFilter
    global fond
    fr_ = f(c, T - .05, T).convert("RGB"); vide = Image.new("RGB", (W, H), (255, 0, 255)); vrai = fond
    fond = lambda *a, **k: vide.copy()   # 2e rendu sur fond témoin : les cases beiges (0,00 %) ne se confondent plus avec le décor
    try: temoin = f(c, T - .05, T).convert("RGB")
    finally: fond = vrai
    diff = ImageChops.difference(temoin, vide).convert("L").point(lambda v: 255 if v > 6 else 0)
    diff = diff.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    return fr_.crop((0, y0, W, y1)), diff.crop((0, y0, W, y1))

def _poser(im, bande, masque, top, bas):
    h = bas - top; k = min(1.0, h / bande.height); w2, h2 = int(W * k), int(bande.height * k)
    im.paste(bande.resize((w2, h2), Image.LANCZOS), ((W - w2) // 2, top + (h - h2) // 2), masque.resize((w2, h2), Image.LANCZOS))

def carrousel(c, pre):
    base = fond(label=LABEL).crop((0, 0, W, HC)); sc = dict((f.__name__, T) for f, T in SCENES)
    def pied(d, cta=False):
        d.text((W // 2, HC - 40), "Constats sur les cours de clôture, pas des prévisions. Pas un conseil en investissement.",
               font=F(M, 19), fill=GRIS, anchor="mm")
    # 1 · la carte + le décompte
    im = base.copy(); b, m = _bande(c, s_carte, sc["s_carte"], 180, 1660); _poser(im, b, m, 140, 1120); d = ImageDraw.Draw(im)
    parts = [(f"{c['hausses']} hausses", VERT), ("  ·  ", GRIS), (f"{c['stables']} stables", GRIS), ("  ·  ", GRIS), (f"{c['baisses']} baisses", ROUGE)]
    fb = F(MB, 44); x = W / 2 - sum(d.textlength(t, font=fb) for t, _ in parts) / 2
    for t, col in parts: d.text((x, 1175), t, font=fb, fill=col, anchor="lm"); x += d.textlength(t, font=fb)
    d.text((W // 2, 1245), "Glisse pour voir où est allé l'argent", font=F(B, 30), fill=OR, anchor="mm"); pied(d)
    im.save(f"{pre}_1.jpg", quality=92)
    # 2 · les capitaux
    im = base.copy(); b, m = _bande(c, s_argent, sc["s_argent"], 190, 1790); _poser(im, b, m, 140, 1265); pied(ImageDraw.Draw(im))
    im.save(f"{pre}_2.jpg", quality=92)
    # 3 · les extrêmes + fin
    im = base.copy(); b, m = _bande(c, s_extremes, sc["s_extremes"], 280, 1500); _poser(im, b, m, 140, 1040); d = ImageDraw.Draw(im)
    cta = essai.cta(); fb = F(B, 40); tw = d.textlength(cta, font=fb)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 1065, W / 2 + tw / 2 + 50, 1145), 40, fill=FORET)
    d.text((W / 2, 1105), cta, font=fb, fill=OR, anchor="mm")
    d.text((W // 2, 1190), "campusbourse.com", font=F(MB, 40), fill=FORET, anchor="mm")
    d.text((W // 2, 1245), TAG, font=F(B, 20), fill=FORET, anchor="mm"); pied(d)
    im.save(f"{pre}_3.jpg", quality=92)

if __name__ == "__main__":
    a = sys.argv; noms = json.load(open(a[a.index("--noms") + 1], encoding="utf-8")) if "--noms" in a else None
    c = preparer(a[1], noms)
    if "--carrousel" in a:
        carrousel(c, a[a.index("--carrousel") + 1]); print("ok carrousel", c["top_n"], round(c["top_part"], 1))
    elif "--images" in a:
        pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(SCENES): f(c, T - .05, T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok", c["top_n"], round(c["top_part"], 1))
    else:
        main(c, a[2], "--sans-musique" not in a)
