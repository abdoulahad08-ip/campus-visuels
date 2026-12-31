"""« LE SECRET DU JOUR » — un mécanisme de la bourse expliqué avec un vrai titre de la BRVM (validé le 18/12/2026).
Sorties : Reel 1080x1920 (Facebook 13h, TikTok 12h) et document PDF 1080x1350 (LinkedIn 12h30).

secret.json :
{"numero": 1, "titre": "La division de cours",
 "accroche": ["ligne 1", "ligne 2", "question ?"],          # 2 à 4 lignes courtes
 "etapes": [{"titre": "Vendredi 23 octobre 2026",
             "cartes": [{"label": "Cours", "valeur": "43 850 F", "detail": "facultatif"}, ...],   # 1 à 3 cartes
             "bandeau": "Valeur : 43 850 F",  "couleur": "vert|rouge|or|foret"}, ...],              # 1 à 3 étapes
 "secret": ["ligne", ...],                                    # 2 à 4 lignes : la révélation
 "retenir": "une phrase",  "question": "question pour les commentaires ?",
 "methode": ["2 ou 3 phrases : comment Campus Bourse permet de vérifier ce mécanisme (fonctionnalités réelles seulement)"],
 "cta_commentaire": "Commente une société de la BRVM",  "cta_fin": ["ligne 1 (tension)", "ligne 2"],
 "mention": "phrase propre au secret (facultatif)", "sources": "texte pour sources.txt (jamais affiché)"}
Chaque chiffre doit venir d'un BOC, du classeur v8 ou d'un calcul simple sur ces données. Aucun statut, score, verdict, prévision.

Usage : python3 -I outils/reel_secret.py secret.json --reel out.mp4 [--pdf out.pdf] [--images prefixe] [--sans-musique]
"""
import json, os, sys, math, subprocess, tempfile, shutil
import os as _os, sys as _sys, re
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import essai
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reel_une import (W, H, F, B, M, MB, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG, ease, back, fond, wrap, encode)
from logo import badge

LABEL = "LE SECRET DU JOUR"
MENT = "Information et éducation financière. Pas un conseil en investissement."
COUL = {"vert": VERT, "rouge": ROUGE, "or": OR, "foret": FORET}
HP = 1350
def A(a): return int(255 * max(0, min(1, a)))

def toile(h):
    im = fond(label=LABEL)
    return im if h == H else im.crop((0, 0, W, h))

def pied(d, h, c):
    t = c.get("mention") or MENT
    d.text((W // 2, h - (70 if h == H else 40)), t, font=F(M, 19), fill=GRIS, anchor="mm")

def lignes(d, y, L, f, col, a_of, gap=1.18, mw=W - 160):
    """Écrit des lignes centrées (avec retour à la ligne) ; a_of(k) donne l'opacité de la ligne k. Renvoie le y final."""
    k = 0
    for l in L:
        for w in wrap(d, l, f, mw):
            a = a_of(k)
            if a > 0: d.text((W // 2, y), w, font=f, fill=col + (A(a),), anchor="mm")
            y += int(f.size * gap); k += 1
    return y

def taille(d, L, base, mw=W - 160, mini=44):
    s = base
    while s > mini and max(d.textlength(w, font=F(MB, s)) for l in L for w in [l]) > mw * 1.9: s -= 4
    return s

# ---------- scènes (t, T, h) ----------
def s_accroche(c, t, T, h=H):
    im = toile(h); d = ImageDraw.Draw(im, "RGBA"); y0 = int(h * (.3 if h == H else .26))
    tag = f"LE SECRET DE LA BOURSE · N° {c['numero']}"; fb = F(B, 30); tw = d.textlength(tag, font=fb); a = ease(t / .4)
    d.rounded_rectangle((W / 2 - tw / 2 - 36, y0 - 34, W / 2 + tw / 2 + 36, y0 + 34), 34, fill=FORET + (A(a),))
    d.text((W / 2, y0), tag, font=fb, fill=OR + (A(a),), anchor="mm")
    L = c["accroche"]; s = taille(d, L, 84); y = y0 + 150
    n = len(L)
    for k, l in enumerate(L):
        last = k == n - 1; f = F(MB, s if not last else int(s * 1.08)); col = OR if last else FORET
        y = lignes(d, y, [l], f, col, lambda j, k=k: ease((t - .35 - .45 * k) / .4)) + 18
    if h == H and t > .35 + .45 * n + .4 and not L[-1].strip().endswith("?"):
        d.text((W // 2, y + 120), "?", font=F(MB, int(150 + 14 * math.sin(t * 6))), fill=FORET + (50,), anchor="mm")
    pied(d, h, c); return im

def s_etape(c, k, t, T, h=H):
    e = c["etapes"][k]; im = toile(h); d = ImageDraw.Draw(im, "RGBA")
    y0 = 560 if h == H else 190
    d.text((W // 2, y0), e["titre"], font=F(MB, 56), fill=FORET + (A(ease(t / .35)),), anchor="mm")
    C = e["cartes"]; n = len(C); gap = 30; cw = (W - 140 - gap * (n - 1)) / n; ch = 330 if n > 1 else 360
    yc = y0 + 90
    for j, cd in enumerate(C):
        a = back((t - .25 - .25 * j) / .5)
        if a <= 0: continue
        x = 70 + j * (cw + gap); cx = x + cw / 2
        d.rounded_rectangle((x, yc, x + cw, yc + ch), 32, fill=CARTE + (255,), outline=BORD + (255,), width=3)
        al = A(min(1, a))
        fl = F(B, 28 if n > 2 else 32); LL = wrap(d, cd["label"].upper(), fl, cw - 40)
        while len(LL) > 2: fl = F(B, fl.size - 2); LL = wrap(d, cd["label"].upper(), fl, cw - 40)
        for i, w in enumerate(LL): d.text((cx, yc + 70 - (len(LL) - 1) * 17 + i * 34), w, font=fl, fill=GRIS + (al,), anchor="mm")
        fv = F(MB, 76 if n > 2 else 96 if n == 2 else 120)
        while d.textlength(cd["valeur"], font=fv) > cw - 40: fv = F(MB, fv.size - 4)
        d.text((cx, yc + 175), cd["valeur"], font=fv, fill=FORET + (al,), anchor="mm")
        if cd.get("detail"):
            fd = F(M, 28)
            for i, w in enumerate(wrap(d, cd["detail"], fd, cw - 40)[:2]):
                d.text((cx, yc + 265 + i * 34), w, font=fd, fill=GRIS + (al,), anchor="mm")
    if e.get("bandeau"):
        a = ease((t - .35 - .25 * n - .3) / .4); col = COUL.get(e.get("couleur", "foret"), FORET)
        yb = yc + ch + 60; fb = F(MB, 52); txt = e["bandeau"]
        while d.textlength(txt, font=fb) > W - 220: fb = F(MB, fb.size - 3)
        d.rounded_rectangle((70, yb, W - 70, yb + 130), 40, fill=col + (A(a),))
        d.text((W / 2, yb + 65), txt, font=fb, fill=(OR if col == FORET else CARTE) + (A(a),), anchor="mm")
        if e.get("note"):
            lignes(d, yb + 200, [e["note"]], F(B, 40), FORET, lambda j: ease((t - .35 - .25 * n - .8) / .4))
    pied(d, h, c); return im

def s_secret(c, t, T, h=H):
    im = toile(h); d = ImageDraw.Draw(im, "RGBA"); y0 = int(h * (.33 if h == H else .22))
    a = back(t / .5)
    if a > 0:
        fb = F(MB, int(64 * min(1.1, a))); d.text((W // 2, y0), "🔑 LE SECRET".replace("🔑 ", ""), font=fb, fill=OR, anchor="mm")
    d.line((W / 2 - 120, y0 + 60, W / 2 + 120, y0 + 60), fill=OR + (A(ease(t / .5)),), width=5)
    y = y0 + 150
    for k, l in enumerate(c["secret"]):
        f = F(MB, 62) if k == 0 else F(B, 50)
        y = lignes(d, y, [l], f, FORET, lambda j, k=k: ease((t - .4 - .7 * k) / .45)) + 26
    pied(d, h, c); return im

def s_methode(c, t, T, h=H):
    """Diapo « VÉRIFIE-LE TOI-MÊME » (ex-« La méthode Campus Bourse », renommée le 31/12/2026) : comment on vérifie ce mécanisme (faits, fonctionnalités réelles, aucun verdict)."""
    im = toile(h); d = ImageDraw.Draw(im, "RGBA"); y0 = int(h * (.3 if h == H else .2))
    a = ease(t / .4)
    d.text((W // 2, y0), "VÉRIFIE-LE TOI-MÊME", font=F(B, 36), fill=OR + (A(a),), anchor="mm")
    d.line((W / 2 - 140, y0 + 40, W / 2 + 140, y0 + 40), fill=OR + (A(a),), width=4)
    y = y0 + 120
    for k, l in enumerate(c["methode"]):
        b = ease((t - .4 - .6 * k) / .45); f = F(B, 46); L = wrap(d, l, f, W - 300)
        bh = len(L) * 58 + 50
        d.rounded_rectangle((90, y, W - 90, y + bh), 30, fill=CARTE + (A(b),), outline=BORD + (A(b),), width=3)
        d.ellipse((120, y + bh / 2 - 26, 172, y + bh / 2 + 26), fill=FORET + (A(b),))
        d.text((146, y + bh / 2), str(k + 1), font=F(MB, 30), fill=OR + (A(b),), anchor="mm")
        for i, w in enumerate(L): d.text((205, y + 25 + 29 + i * 58), w, font=f, fill=FORET + (A(b),), anchor="lm")
        y += bh + 28
    pied(d, h, c); return im

def s_retenir(c, t, T, h=H):
    im = toile(h); d = ImageDraw.Draw(im, "RGBA"); y0 = int(h * (.3 if h == H else .2))
    a = ease(t / .4)
    d.text((W // 2, y0), "À RETENIR", font=F(B, 36), fill=OR + (A(a),), anchor="mm")
    fr_ = F(MB, 56); L = wrap(d, c["retenir"], fr_, W - 220); bh = len(L) * 70 + 90
    d.rounded_rectangle((70, y0 + 50, W - 70, y0 + 50 + bh), 36, fill=FORET + (A(a),))
    for i, w in enumerate(L): d.text((W / 2, y0 + 95 + 35 + i * 70), w, font=fr_, fill=CARTE + (A(a),), anchor="mm")
    y = y0 + 50 + bh + 110; b = ease((t - .9) / .45)
    y = lignes(d, y, [c["question"]], F(MB, 54), FORET, lambda j: b)
    s = 1 + .03 * math.sin(t * 5) * (t > 1.5) if h == H else 1; txt = c.get("cta_commentaire", "Réponds en commentaire"); fb = F(B, int(42 * s)); tw = d.textlength(txt, font=fb)
    b2 = ease((t - 1.3) / .4); yb = y + 50
    d.rounded_rectangle((W / 2 - tw / 2 - 50, yb, W / 2 + tw / 2 + 50, yb + 96), 48, outline=FORET + (A(b2),), width=4, fill=CARTE + (A(b2),))
    d.text((W / 2, yb + 48), txt, font=fb, fill=FORET + (A(b2),), anchor="mm")
    pied(d, h, c); return im

def s_fin(c, t, T, h=H):
    im = toile(h) if h != H else fond(False); a = ease(t / .6); d = ImageDraw.Draw(im, "RGBA")
    y0 = int(h * .23); lg = badge(200 if h == H else 170, "hd"); im.paste(lg, ((W - lg.width) // 2, y0), lg); d = ImageDraw.Draw(im, "RGBA")
    y = y0 + lg.height + 90
    f1 = c.get("cta_fin", ["Ne devine plus.", "Vérifie les chiffres de tes sociétés."])
    g1, g2 = F(M, 44), F(MB, 50)
    while d.textlength(f1[0], font=g1) > W - 140: g1 = F(M, g1.size - 2)
    while d.textlength(f1[1], font=g2) > W - 140: g2 = F(MB, g2.size - 2)
    d.text((W // 2, y), f1[0], font=g1, fill=GRIS + (A(a),), anchor="mm")
    d.text((W // 2, y + 70), f1[1], font=g2, fill=FORET + (A(a),), anchor="mm")
    b = ease((t - .5) / .6); cta = essai.cta(); s = 1 + .025 * math.sin(t * 5) * (t > 1.1) if h == H else 1
    fb = F(B, int(50 * s)); tw = d.textlength(cta, font=fb); yb = y + 180
    d.rounded_rectangle((W / 2 - tw / 2 - 70, yb, W / 2 + tw / 2 + 70, yb + 120), 60, fill=FORET + (A(b),))
    d.text((W / 2, yb + 60), cta, font=fb, fill=OR + (A(b),), anchor="mm")
    d.text((W // 2, yb + 200), "campusbourse.com", font=F(MB, 54), fill=FORET + (A(b),), anchor="mm")
    d.text((W // 2, h - (150 if h == H else 100)), TAG, font=F(B, 24), fill=FORET, anchor="mm")
    pied(d, h, c); return im

def scenes(c):
    S = [(lambda c, t, T, h=H: s_accroche(c, t, T, h), 1.2 + .45 * len(c["accroche"]) + 1.2)]
    for k, e in enumerate(c["etapes"]):
        S.append((lambda c, t, T, h=H, k=k: s_etape(c, k, t, T, h), 1.6 + .25 * len(e["cartes"]) + 1.8 + (.8 if e.get("note") else 0)))
    S += [(lambda c, t, T, h=H: s_secret(c, t, T, h), .9 + .7 * len(c["secret"]) + 1.8),
] + ([(lambda c, t, T, h=H: s_methode(c, t, T, h), 1.2 + .6 * len(c["methode"]) + 1.8)] if c.get("methode") else []) + [
          (lambda c, t, T, h=H: s_retenir(c, t, T, h), 4.2), (lambda c, t, T, h=H: s_fin(c, t, T, h), 3.0)]
    return S

def verifier(c):
    assert 2 <= len(c["accroche"]) <= 4 and 1 <= len(c["etapes"]) <= 3 and 2 <= len(c["secret"]) <= 4, "longueurs"
    for e in c["etapes"]: assert 1 <= len(e["cartes"]) <= 3
    txt = json.dumps({k: v for k, v in c.items() if k != "sources"}, ensure_ascii=False).lower()
    for mot in ["achetable", "ne pas acheter", "zone d'achat", "vraie valeur", "vraie note", "score qualité", "solide ou", "note du titre", "surveiller", "à éviter", "score", "verdict", "prix sécurisé", "valeur intrinsèque",
                "marge de sécurité", "temps réel", "va monter", "va baisser", "prévision :"]:
        assert mot not in txt, f"mot interdit : {mot}"

def reel(c, out, musique=True):
    S = scenes(c); tmpd = tempfile.mkdtemp(); files = []
    for k, (f, T) in enumerate(S):
        o = os.path.join(tmpd, f"s{k}.mp4"); encode(lambda t, TT, f=f: f(c, t, TT), T, o, k > 0, k < len(S) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files)); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    if musique:
        import musique_douce
        wav = os.path.join(tmpd, "m.wav"); musique_douce.ecrire(wav, musique_douce.piste(sum(T for _, T in S), "secret"))
        t2 = out + ".son.tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", t2], check=True); os.replace(t2, tmp)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok reel", out, round(sum(T for _, T in S), 1), "s")

def pdf(c, out, prefixe=None):
    P = [f(c, T + 5, T, HP).convert("RGB") for f, T in scenes(c)]
    P[0].save(out, save_all=True, append_images=P[1:], resolution=150)
    if prefixe:
        for k, p in enumerate(P): p.save(f"{prefixe}_p{k + 1}.jpg", quality=90)
    print("ok pdf", out, len(P), "pages")

if __name__ == "__main__":
    a = sys.argv; c = json.load(open(a[1], encoding="utf-8")); verifier(c)
    if "--images" in a:
        pre = a[a.index("--images") + 1]
        for k, (f, T) in enumerate(scenes(c)): f(c, T + 5, T).convert("RGB").save(f"{pre}_{k}.jpg", quality=88)
        print("ok images")
    if "--pdf" in a: pdf(c, a[a.index("--pdf") + 1], a[a.index("--images") + 1] if "--images" in a else None)
    if "--reel" in a: reel(c, a[a.index("--reel") + 1], "--sans-musique" not in a)
