"""Reel COMMENTÉ (voix d'homme jeune, dynamique et posée = voix « D », choisie par l'utilisateur le 01/01/2027),
sous-titres mot par mot (mot dit en or), icônes animées expliquées, compteurs. 1080x1920, 30 i/s, thème sombre, logo.

Usage : python3 -I outils/reel_voix.py script.json sortie.mp4 [--images prefixe] [--clair]
  --clair : fond blanc/ivoire (décision du 01/01/2027) : MARDI et JEUDI pour toutes les vidéos, MERCREDI pour la démo (date de publication)
Prérequis (une fois) : pip install --break-system-packages piper-tts onnxruntime num2words ;
  voix téléchargée automatiquement dans ~/.cache/campus-voix (huggingface rhasspy/piper-voices fr_FR-upmc-medium, locuteur « pierre »).

script.json :
  source, mention (facultatif), controle [[expr, attendu], …] (facultatif, comme reel_lecon)
  scenes : liste de scènes, chacune avec "dit" (texte dit ET sous-titré, chiffres en chiffres : « 365 000 F ») et un "type" :
    choc     : surtitre, grand [1-3 lignes, dernière en or], icone
    compteur : a (nombre), suffixe (« F »), label, icone      -> le nombre défile de 0 à a
    icones   : items [[icone, légende], …] (2 à 4)              -> chaque icône apparaît quand la voix la nomme
    texte    : surtitre, texte, icone                            -> règle, piège, leçon
    geste    : texte                                             -> « TON GESTE DU JOUR »
    barres   : titre, unite, annees [..], valeurs [..], signe (bool), total (texte), or (index en or) -> barres animées\n    ecran    : image, crop, focus, titre (capture du site ; zones interdites du CATALOGUE hors crop) -> zoom + cadre or\n    fin      : ajoutée d'office ; texte dit IMPOSÉ (FIN_DIT, décision du 01/01/2027) : fiche complète, fiabilité des données, villes, compte gratuit
  Icônes dessinées (pas d'emoji) : piece, calendrier, taxi, tasse, telephone, tirelire, cible, alerte, coche, graphique, banque, loupe, horloge.
Chaque scène dure le temps de sa phrase + 0,5 s. Musique douce baissée sous la voix.
Interdits : ceux de reel_lecon.verifier (promesse de gain, achetez/vendez, etc.) ; rien sur notre méthode (REGLES_24DEC §9).
"""
import json, os, sys, math, re, wave, subprocess, tempfile, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import reel_demo as R
import reel_lecon as L
from reel_une import F, B, M, MB, wrap, ease, back
from PIL import Image, ImageDraw

# --- Pillow ignore l'alpha du texte sur une image RGB : le texte « en fondu » s'affichait d'un coup. Correctif local. ---
from PIL import ImageDraw as _ID
_orig_Draw, _orig_text = _ID.Draw, _ID.ImageDraw.text
def _Draw(im, mode=None):
    d = _orig_Draw(im, mode); d._cb_img = im; return d
def _text(self, xy, text, fill=None, font=None, anchor=None, *args, **kw):
    img = getattr(self, "_cb_img", None)
    if img is None or not (isinstance(fill, tuple) and len(fill) == 4) or fill[3] >= 250 or img.mode != "RGB":
        return _orig_text(self, xy, text, fill, font, anchor, *args, **kw)
    if fill[3] <= 2: return
    x0, y0, x1, y1 = [int(v) for v in self.textbbox(xy, text, font=font, anchor=anchor)]
    x0, y0 = max(0, x0 - 2), max(0, y0 - 2); x1, y1 = min(img.width, x1 + 2), min(img.height, y1 + 2)
    if x1 <= x0 or y1 <= y0: return
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    _orig_text(_orig_Draw(m), (xy[0] - x0, xy[1] - y0), text, fill=fill[3], font=font, anchor=anchor)
    img.paste(Image.new("RGB", m.size, fill[:3]), (x0, y0), m)
_ID.Draw = _Draw; _ID.ImageDraw.text = _text

VOIX = ("upmc/medium/fr_FR-upmc-medium", 1, 1.08)   # modèle, locuteur (pierre), lenteur
CACHE = os.path.expanduser("~/.cache/campus-voix")
SR = 22050

# ---------- voix ----------
def _modele():
    os.makedirs(CACHE, exist_ok=True); base = os.path.join(CACHE, os.path.basename(VOIX[0]))
    for e in ("onnx", "onnx.json"):
        if not os.path.exists(base + "." + e):
            subprocess.run(["curl", "-sfL", "-m", "300", "-o", base + "." + e,
                            f"https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/{VOIX[0]}.{e}"], check=True)
    return base + ".onnx"

def prononcer(t):
    from num2words import num2words
    t = t.replace("\u00a0", " ").replace("×", "fois").replace("%", " pour cent").replace("campusbourse.com", "campus bourse point com")
    t = re.sub(r"(\d) (\d{3})", r"\1\2", t); t = re.sub(r"(\d) (\d{3})", r"\1\2", t)
    t = re.sub(r"(\d+),(\d+)", lambda m: num2words(int(m[1]), lang="fr") + " virgule " + num2words(int(m[2]), lang="fr"), t)
    t = re.sub(r"\d+", lambda m: num2words(int(m[0]), lang="fr"), t)
    t = re.sub(r"\bF\b", "francs", t); t = re.sub(r"\bFCFA\b", "francs CFA", t); t = re.sub(r"\bMd\b", "milliards", t)
    return t

_V = None
def synth(texte, path):
    global _V
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    if _V is None: _V = PiperVoice.load(_modele())
    raw = path + ".raw.wav"
    with wave.open(raw, "wb") as w:
        _V.synthesize_wav(prononcer(texte), w, syn_config=SynthesisConfig(speaker_id=VOIX[1], length_scale=VOIX[2], noise_scale=.6, noise_w_scale=.7))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-45dB,"
                    "highpass=f=70,acompressor=threshold=-18dB:ratio=3,volume=1.4", "-ar", str(SR), "-ac", "1", path], check=True)
    os.remove(raw)
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

# ---------- icônes ----------
def icone(d, nom, cx, cy, r, a, col=None):
    """Icône vectorielle centrée (cx, cy), rayon r, opacité a."""
    A = R.A(a); O = (col or R.OR2) + (A,); Wt = R.BLANC + (A,); fond = (255, 255, 255, int(A * .08)); lw = max(3, int(r * .09))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fond, outline=O, width=lw)
    s = r * .55
    if nom == "piece":
        d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=Wt, width=lw); d.text((cx, cy), "F", font=F(B, int(s * 1.2)), fill=O, anchor="mm")
    elif nom == "calendrier":
        d.rounded_rectangle((cx - s, cy - s * .8, cx + s, cy + s), 8, outline=Wt, width=lw); d.rectangle((cx - s, cy - s * .8, cx + s, cy - s * .35), fill=O)
        d.text((cx, cy + s * .35), "365", font=F(B, int(s * .6)), fill=Wt, anchor="mm")
    elif nom == "taxi":
        d.rounded_rectangle((cx - s, cy - s * .1, cx + s, cy + s * .5), 10, fill=O); d.polygon([(cx - s * .6, cy - s * .1), (cx - s * .35, cy - s * .6), (cx + s * .35, cy - s * .6), (cx + s * .6, cy - s * .1)], fill=O)
        for x in (-.55, .55): d.ellipse((cx + s * x - s * .22, cy + s * .35, cx + s * x + s * .22, cy + s * .8), fill=Wt)
    elif nom == "tasse":
        d.rounded_rectangle((cx - s * .7, cy - s * .4, cx + s * .4, cy + s * .7), 10, outline=Wt, width=lw); d.arc((cx + s * .2, cy - s * .2, cx + s * .8, cy + s * .4), -90, 90, fill=Wt, width=lw)
        for x in (-.4, 0): d.arc((cx + s * x - s * .15, cy - s * 1.0, cx + s * x + s * .15, cy - s * .5), 90, 270, fill=O, width=lw)
    elif nom == "telephone":
        d.rounded_rectangle((cx - s * .5, cy - s, cx + s * .5, cy + s), 14, outline=Wt, width=lw); d.ellipse((cx - 6, cy + s * .7 - 6, cx + 6, cy + s * .7 + 6), fill=O)
    elif nom == "tirelire":
        d.ellipse((cx - s, cy - s * .6, cx + s * .8, cy + s * .7), outline=Wt, width=lw); d.rectangle((cx - s * .3, cy - s * .75, cx + s * .2, cy - s * .62), fill=O)
        d.ellipse((cx + s * .3, cy - s * .2, cx + s * .45, cy - s * .05), fill=Wt)
        for x in (-.6, .3): d.rectangle((cx + s * x, cy + s * .6, cx + s * x + s * .2, cy + s * .9), fill=Wt)
    elif nom == "cible":
        for k in (1, .62, .25): d.ellipse((cx - s * k, cy - s * k, cx + s * k, cy + s * k), outline=O if k != .62 else Wt, width=lw)
    elif nom == "alerte":
        d.polygon([(cx, cy - s), (cx + s, cy + s * .8), (cx - s, cy + s * .8)], outline=O, width=lw)
        d.text((cx, cy + s * .2), "!", font=F(B, int(s * 1.1)), fill=O, anchor="mm")
    elif nom == "coche":
        d.line([(cx - s * .6, cy), (cx - s * .15, cy + s * .5), (cx + s * .7, cy - s * .5)], fill=O, width=lw * 2, joint="curve")
    elif nom == "graphique":
        d.line([(cx - s, cy + s), (cx - s, cy - s)], fill=Wt, width=lw); d.line([(cx - s, cy + s), (cx + s, cy + s)], fill=Wt, width=lw)
        d.line([(cx - s * .8, cy + s * .5), (cx - s * .2, cy), (cx + s * .2, cy + s * .25), (cx + s * .8, cy - s * .6)], fill=O, width=lw, joint="curve")
    elif nom == "banque":
        d.polygon([(cx, cy - s), (cx + s, cy - s * .45), (cx - s, cy - s * .45)], fill=O)
        for x in (-.7, -.23, .23, .7): d.rectangle((cx + s * x - s * .1, cy - s * .35, cx + s * x + s * .1, cy + s * .6), fill=Wt)
        d.rectangle((cx - s, cy + s * .65, cx + s, cy + s * .8), fill=O)
    elif nom == "loupe":
        d.ellipse((cx - s * .8, cy - s * .8, cx + s * .3, cy + s * .3), outline=Wt, width=lw); d.line([(cx + s * .2, cy + s * .2), (cx + s * .85, cy + s * .85)], fill=O, width=lw * 2)
    elif nom == "horloge":
        d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=Wt, width=lw); d.line([(cx, cy), (cx, cy - s * .65)], fill=O, width=lw); d.line([(cx, cy), (cx + s * .45, cy)], fill=O, width=lw)

def icone_anim(im, nom, cx, cy, r, t, t0=0.0, col=None):
    """Apparition avec léger rebond, puis respiration douce."""
    p = (t - t0) / .45
    if p <= 0: return
    sc = back(min(1, p)) * (1 + .03 * math.sin((t - t0) * 3.2)); rr = max(1, int(r * sc))
    d = ImageDraw.Draw(im, "RGBA"); icone(d, nom, cx, cy, rr, ease(p), col)

# ---------- sous-titres ----------
def mots_temps(dit, dur):
    dit = re.sub(r" ([?!:;])", "\u00a0\\1", L.nb(dit))
    mots = dit.split(" "); poids = [max(1, len(prononcer(m))) for m in mots]; tot = sum(poids); t = 0; out = []
    for m, p in zip(mots, poids): out.append((m, t, t + dur * p / tot)); t += dur * p / tot
    return out

def sous_titres(im, mt, t):
    """Groupes de ≤ 4 mots (coupés après une ponctuation), mot en cours en or, petit rebond."""
    if not mt: return
    groupes, g = [], []
    for w in mt:
        g.append(w)
        if len(g) >= 4 or re.search(r"[.,;:?!]$", w[0]): groupes.append(g); g = []
    if g: groupes.append(g)
    cur = next((g for g in groupes if g[0][1] <= t < g[-1][2] + .15), None)
    if cur is None:
        if t >= groupes[-1][-1][2]: cur = groupes[-1]
        else: return
    d = ImageDraw.Draw(im, "RGBA"); f = F(B, 62); esp = d.textlength(" ", font=f)
    txt = [w[0] for w in cur]; larg = sum(d.textlength(x, font=f) for x in txt) + esp * (len(txt) - 1)
    while larg > R.W - 120: f = F(B, f.size - 4); esp = d.textlength(" ", font=f); larg = sum(d.textlength(x, font=f) for x in txt) + esp * (len(txt) - 1)
    y = 1520; x = (R.W - larg) / 2
    d.rounded_rectangle((x - 34, y - 58, x + larg + 34, y + 58), 30, fill=(0, 0, 0, 150))
    for w, a, b in cur:
        on = a <= t < b; dy = -6 * math.sin(min(1, (t - a) / .15) * math.pi) if on else 0
        d.text((x, y + dy), w, font=f, fill=((230, 170, 60) if on else (242, 238, 228)) + (255,), anchor="lm"); x += d.textlength(w, font=f) + esp

# ---------- scènes ----------
def base(c, prog):
    im = R.fond(); R.entete(im, prog); return im

def sc_choc(c, s, t, T, prog):
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA")
    if s.get("surtitre"): d.text((R.W // 2, 330), s["surtitre"], font=F(MB, 28), fill=R.OR2 + (255,), anchor="mm")
    if s.get("icone"): icone_anim(im, s["icone"], R.W // 2, 560, 120, t)
    Lg = s["grand"]; f = F(B, 96)
    while max(d.textlength(l, font=f) for l in Lg) > R.W - 120: f = F(B, f.size - 2)
    n = len(Lg); mt = s["_mt"]
    for k, l in enumerate(Lg):
        t0 = mt[min(len(mt) - 1, int(k * len(mt) / n))][1] if mt else 0
        a = ease((t - t0 + .1) / .35)
        d.text((R.W // 2, 860 + k * f.size * 1.25 + 30 * (1 - a)), l, font=f, fill=(R.OR2 if k == n - 1 else R.BLANC) + (R.A(a),), anchor="mm")
    return im

def sc_compteur(c, s, t, T, prog):
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA")
    if s.get("icone"): icone_anim(im, s["icone"], R.W // 2, 540, 120, t)
    p = ease(min(1, t / max(.8, s["_dur"] * .8))); v = s["a"] * p
    txt = L.nb(f"{int(round(v)):,}".replace(",", " ") + (s.get("suffixe") and " " + s["suffixe"] or ""))
    f = F(B, 130)
    while d.textlength(txt, font=f) > R.W - 100: f = F(B, f.size - 4)
    d.text((R.W // 2, 880), txt, font=f, fill=R.OR2 + (255,), anchor="mm")
    d.text((R.W // 2, 1010), s.get("label", ""), font=F(M, 46), fill=R.PALE + (R.A(ease(t / .5)),), anchor="mm")
    if p >= 1: d.line((R.W // 2 - 200, 1070, R.W // 2 + 200, 1070), fill=R.OR2 + (R.A(ease((t - s["_dur"] * .8) / .3)),), width=5)
    return im

def sc_icones(c, s, t, T, prog):
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA"); it = s["items"]; n = len(it); mt = s["_mt"]
    if s.get("surtitre"): d.text((R.W // 2, 420), s["surtitre"], font=F(B, 34), fill=R.OR2 + (255,), anchor="mm")
    xs = [R.W * (k + 1) / (n + 1) for k in range(n)]; r = 105 if n <= 3 else 90
    for k, (nom, leg) in enumerate(it):
        # apparition quand la voix prononce la légende (1er mot qui y correspond), sinon réparti
        cle = leg.split()[-1].lower().strip(".,;:!?"); t0 = next((a for w, a, b in mt if cle in w.lower()), k * s["_dur"] / n)
        icone_anim(im, nom, int(xs[k]), 820, r, t, t0 - .1)
        a = ease((t - t0) / .4)
        fl = F(MB, 38 if n <= 3 else 32); Ll = wrap(d, leg, fl, R.W / (n + .3))
        for j, l in enumerate(Ll): d.text((xs[k], 980 + j * 46), l, font=fl, fill=R.BLANC + (R.A(a),), anchor="mm")
    if s.get("somme"):
        a = ease((t - s["_dur"] * .75) / .4)
        d.text((R.W // 2, 1190), s["somme"], font=F(B, 64), fill=R.OR2 + (R.A(a),), anchor="mm")
    return im

def sc_texte(c, s, t, T, prog, titre=None):
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .4)
    if s.get("icone"): icone_anim(im, s["icone"], R.W // 2, 480, 105, t)
    st = titre or s.get("surtitre", "")
    d.text((R.W // 2, 650), st, font=F(B, 36), fill=R.OR2 + (R.A(a),), anchor="mm")
    d.line((R.W // 2 - 60, 695, R.W // 2 + 60, 695), fill=R.OR2 + (R.A(a),), width=4)
    f = F(B, 64); Lt = wrap(d, s["texte"], f, R.W - 150)
    while len(Lt) > 5: f = F(B, f.size - 4); Lt = wrap(d, s["texte"], f, R.W - 150)
    for k, l in enumerate(Lt):
        ak = ease((t - .25 - .2 * k) / .4)
        d.text((R.W // 2, 800 + k * f.size * 1.3 + 20 * (1 - ak)), l, font=f, fill=R.BLANC + (R.A(ak),), anchor="mm")
    return im

FIN_DIT = ("Pour consulter la fiche complète, la fiabilité des données et suivre les sociétés cotées à la BRVM depuis Abidjan, "
           "Dakar, Cotonou, Lomé, Ouagadougou, Niamey ou Bamako, ouvrez un compte gratuit sur campusbourse.com.")   # décision de l'utilisateur, 01/01/2027

def sc_fin(c, s, t, T, prog):
    """Fin commune à TOUTES les vidéos (01/01/2027) : logo, 3 bénéfices, villes, bouton, site."""
    im = R.fond(); d = ImageDraw.Draw(im, "RGBA"); a = ease(t / .5)
    d.rounded_rectangle((60, 52, R.W - 60, 60), 4, fill=R.OR2 + (255,))
    from logo import negatif, badge
    lg = badge(170, "hd") if R.CLAIR else negatif(130, devise=True); lay = Image.new("RGBA", lg.size); lay.paste(lg, (0, 0))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); im.paste(lay, ((R.W - lg.width) // 2, 250), lay); d = ImageDraw.Draw(im, "RGBA")
    mt = s["_mt"]
    def quand(mot, defaut):
        return next((x for w, x, y in mt if mot in w.lower()), defaut)
    items = [("loupe", "La fiche complète", quand("fiche", .3)), ("coche", "La fiabilité des données", quand("fiabilit", 1.2)),
             ("graphique", "Le suivi des sociétés cotées", quand("suivre", 2.2))]
    for k, (ic, txt, t0) in enumerate(items):
        y = 640 + k * 150; icone_anim(im, ic, 250, y, 52, t, t0 - .1)
        d.text((330, y), txt, font=F(MB, 44), fill=R.BLANC + (R.A(ease((t - t0) / .4)),), anchor="lm")
    t1 = quand("abidjan", 3.5); villes = ["Abidjan", "Dakar", "Cotonou", "Lomé", "Ouagadougou", "Niamey", "Bamako"]
    for k, v in enumerate(villes):
        tv = quand(v.lower()[:4], t1 + .3 * k); av = ease((t - tv) / .3)
        rang, n = (0, 4) if k < 4 else (1, 3); j = k if k < 4 else k - 4
        x = R.W * (j + .5) / n; y = 1090 + rang * 62
        d.text((x, y), v, font=F(MB, 36), fill=R.OR2 + (R.A(av),), anchor="mm")
    tb = quand("ouvrez", s["_dur"] * .8); b = ease((t - tb) / .4); sc = 1 + .03 * math.sin(t * 5) * (t > tb + .5)
    cta = "Ouvrez un compte gratuit"; fb = F(B, int(50 * sc)); tw = d.textlength(cta, font=fb); yb = 1250
    d.rounded_rectangle((R.W / 2 - tw / 2 - 60, yb, R.W / 2 + tw / 2 + 60, yb + 112), 56, fill=R.OR2 + (R.A(b),))
    d.text((R.W / 2, yb + 56), cta, font=fb, fill=R.BG + (R.A(b),), anchor="mm")
    d.text((R.W // 2, yb + 180), "campusbourse.com", font=F(MB, 54), fill=R.BLANC + (R.A(b),), anchor="mm")
    return im


def sc_barres(c, s, t, T, prog):
    """Barres animées : chaque année pousse quand la voix la prononce ; négatif en rouge sous la ligne zéro."""
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA"); mt = s["_mt"]
    d.text((R.W // 2, 330), s.get("titre", ""), font=F(B, 40), fill=R.OR2 + (255,), anchor="mm")
    if s.get("unite"): d.text((R.W // 2, 385), s["unite"], font=F(M, 30), fill=R.PALE + (255,), anchor="mm")
    an, va = s["annees"], s["valeurs"]; n = len(va); mx = max(abs(v) for v in va) or 1
    neg = any(v < 0 for v in va); pos = any(v > 0 for v in va)
    top, bot = 520, 1290; y0 = top + (bot - top) * (max(v for v in va + [0]) / (max(v for v in va + [0]) - min(v for v in va + [0])))
    hmax = (bot - top) / ((1 if pos else 0) + (1 if neg else 0) or 1) if False else (bot - top)
    rng = max(v for v in va + [0]) - min(v for v in va + [0]) or 1
    bw = (R.W - 160) / n
    d.line((70, y0, R.W - 70, y0), fill=R.PALE + (160,), width=3)
    for k, (a_, v) in enumerate(zip(an, va)):
        t0 = next((x for w, x, y in mt if str(a_) in w), k * s["_dur"] / n * .8)
        p = ease((t - t0) / .5); h = (bot - top) * abs(v) / rng * p
        x0 = 80 + k * bw + bw * .18; x1 = 80 + (k + 1) * bw - bw * .18
        col = (205, 70, 60) if v < 0 else (R.OR2 if s.get("or") == k else (70, 170, 120))
        if v < 0: d.rounded_rectangle((x0, y0, x1, y0 + max(2, h)), 10, fill=col + (R.A(p),))
        else: d.rounded_rectangle((x0, y0 - max(2, h), x1, y0), 10, fill=col + (R.A(p),))
        lab = L.nb((f"{v:+.2f}".replace(".", ",") if s.get("signe") else f"{v:.2f}".replace(".", ",")).replace("+-", "−").replace("-", "−"))
        ylab = y0 + h + 36 if v < 0 else y0 - h - 36; al = ease((t - t0 - .35) / .3)
        if al > 0: d.text(((x0 + x1) / 2, ylab), lab, font=F(B, 36), fill=R.BLANC + (R.A(al),), anchor="mm")
        dernier = t0
        d.text(((x0 + x1) / 2, (y0 - 30) if v < 0 else (y0 + 34)), str(a_), font=F(MB, 30), fill=R.PALE + (R.A(max(p, .4)),), anchor="mm")
    if s.get("total"):
        a = ease((t - max(dernier + .7, s["_dur"] * .7)) / .4)
        d.text((R.W // 2, 1390), L.nb(s["total"]), font=F(B, 60), fill=R.OR2 + (R.A(a),), anchor="mm")
    return im

def sc_ecran(c, s, t, T, prog):
    """Écran réel du site : zoom progressif vers le focus, cadre or tracé quand la voix arrive au point clé."""
    im = base(c, prog); d = ImageDraw.Draw(im, "RGBA")
    f = F(B, 54); Lt = wrap(d, s.get("titre", ""), f, R.W - 120)
    for k, l in enumerate(Lt): d.text((R.W // 2, 330 + k * f.size * 1.2), l, font=f, fill=R.BLANC + (R.A(ease(t / .4)),), anchor="mm")
    D = s["_dur"]; z = min(1, max(0, (t - .6) / max(1.2, D * .45))); hl = max(0, (t - D * .5) / .8)
    R.ecran(im, s, z, ease(t / .5), 40 * (1 - back(t / .6)) - 80, hl, s.get("rouge", False))
    return im

TYPES = {"choc": sc_choc, "compteur": sc_compteur, "icones": sc_icones, "texte": sc_texte, "barres": sc_barres, "ecran": sc_ecran,
         "geste": lambda c, s, t, T, p: sc_texte(c, dict(s, icone=s.get("icone", "cible")), t, T, p, s.get("surtitre", "TON GESTE DU JOUR")), "fin": sc_fin}

def image(c, s, t, T, prog):
    im = TYPES[s["type"]](c, s, t, T, prog)
    if s["type"] != "fin": sous_titres(im, s["_mt"], t - .15)   # la fin affiche déjà tout à l'écran
    d = ImageDraw.Draw(im, "RGBA"); pied(d, c); return im

def pied(d, c):
    """Source + mention, police réduite jusqu'à tenir dans la largeur (2 lignes max pour la source)."""
    src, men = c.get("source", ""), c.get("mention", "")
    f = F(M, 24); Ls = wrap(d, src, f, R.W - 100)
    y = R.H - 108 - 34 * len(Ls)
    for k, l in enumerate(Ls): d.text((R.W // 2, y + 34 * k), l, font=f, fill=R.PALE + (220,), anchor="mm")
    d.text((R.W // 2, R.H - 108), men, font=f, fill=R.PALE + (220,), anchor="mm")

# ---------- montage ----------
def preparer(c, tmpd):
    t0 = 0
    if c["scenes"][-1]["type"] != "fin": c["scenes"].append({"type": "fin"})
    c["scenes"][-1]["dit"] = FIN_DIT          # fin imposée, identique partout
    for k, s in enumerate(c["scenes"]):
        s["_wav"] = os.path.join(tmpd, f"v{k}.wav"); s["_dur"] = synth(s["dit"], s["_wav"])
        s["_mt"] = mots_temps(s["dit"], s["_dur"]); s["_T"] = max(2.4, s["_dur"] + (.9 if s["type"] == "fin" else .5)); s["_t0"] = t0; t0 += s["_T"]
    return t0

def verifier(c):
    c["scenes"] = [s for s in c["scenes"] if s["type"] != "fin"] + [{"type": "fin", "dit": FIN_DIT}]
    L.verifier({"source": c.get("source"), "controle": c.get("controle", []), "x": [s["dit"] for s in c["scenes"]]})
    txt = json.dumps(c, ensure_ascii=False).lower()
    for m in ("notre méthode", "campusbourse.com/methode", "la méthode campus"): assert m not in txt, f"REGLES §9 : {m}"

def reel(c, out, images_pre=None):
    tmpd = tempfile.mkdtemp(); tot = preparer(c, tmpd)
    if images_pre:
        for k, s in enumerate(c["scenes"]):
            image(c, s, s["_T"] * .7, s["_T"], (s["_t0"] + s["_T"] * .7) / tot).convert("RGB").save(f"{images_pre}_{k}.jpg", quality=90)
        print("ok images", round(tot, 1), "s"); shutil.rmtree(tmpd); return
    files = []
    for k, s in enumerate(c["scenes"]):
        o = os.path.join(tmpd, f"s{k}.mp4")
        R.encode(lambda t, T, s=s: image(c, s, t, T, (s["_t0"] + t) / tot), s["_T"], o, k > 0, k < len(c["scenes"]) - 1); files.append(o)
    lst = os.path.join(tmpd, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in files))
    vid = os.path.join(tmpd, "v.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    # piste voix complète (chaque phrase à son départ de scène + 0,15 s)
    voix = np.zeros(int((tot + .5) * SR), np.float32)
    for s in c["scenes"]:
        with wave.open(s["_wav"]) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        i = int((s["_t0"] + .15) * SR); voix[i:i + len(x)] += x[:len(voix) - i]
    vw = os.path.join(tmpd, "voix.wav")
    with wave.open(vw, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voix, -1, 1) * 32767).astype(np.int16).tobytes())
    import musique_douce
    mw = os.path.join(tmpd, "m.wav"); musique_douce.ecrire(mw, musique_douce.piste(tot, "voix-" + os.path.basename(out)))
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", vw, "-i", mw, "-filter_complex",
                    "[1:a]aresample=44100,asplit=2[v][sc];[2:a]aresample=44100,volume=0.35[m];"
                    "[m][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[md];"
                    "[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out); shutil.rmtree(tmpd); print("ok reel", out, round(tot, 1), "s")

if __name__ == "__main__":
    a = sys.argv[1:]; c = json.load(open(a[0], encoding="utf-8")); verifier(c)
    c.setdefault("mention", "Éducation financière. Pas un conseil en investissement.")
    base_dir = os.path.dirname(os.path.abspath(a[0]))
    for s in c["scenes"]:
        if s.get("image") and not os.path.isabs(s["image"]): s["image"] = os.path.normpath(os.path.join(base_dir, s["image"]))
        for k in ("grand", "texte", "label", "somme"):
            if k in s: s[k] = L.nb(s[k])
    if "--clair" in a:   # fond clair « de temps en temps » (décision du 01/01/2027 : mardi et jeudi)
        R.CLAIR = True; R.BLANC, R.PALE, R.OR2, R.BG = R._FORET, R._GRIS, R.OR, (247, 243, 234)
    reel(c, a[1], a[a.index("--images") + 1] if "--images" in a else None)
