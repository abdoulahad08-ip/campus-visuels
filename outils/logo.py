"""Logo Campus Bourse — NOUVEAUX LOGOS fournis le 22/12/2026 :
  marque/logo_carre_fond_blanc_source.png      (2048x2048 : icône CB, CAMPUS BOURSE, COMPRENDRE • ANALYSER • DÉCIDER, fond blanc)
  marque/logo_horizontal_negatif_source.png    (2400x640 : même logo en blanc sur vert #0B4D36)
badge(h, mode)  -> RGBA : logo sur un badge ivoire arrondi, lisible sur tous les fonds (utilisé par tous les visuels).
   mode "h" = icône + CAMPUS BOURSE ; "hd" = icône + CAMPUS BOURSE + devise ; "v" = logo carré complet (icône, nom, devise).
negatif(h, devise=True) -> RGBA transparent : logo blanc (barres or/vert) à poser directement sur un fond vert foncé.
Ne pas redessiner, recolorer ni déformer le logo : uniquement recadrer et mettre à l'échelle."""
import os
from PIL import Image, ImageDraw
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "..", "marque")
CARRE = os.path.join(M, "logo_carre_fond_blanc_source.png")
NEG = os.path.join(M, "logo_horizontal_negatif_source.png")
CREME = (250, 248, 243)
VERT_LOGO = (11, 77, 54)
_cache = {}

def _carre():
    if "carre" not in _cache:
        a = np.array(Image.open(CARRE).convert("RGB")).astype(float)
        t = np.clip((a.min(axis=2) - 225) / 25.0, 0, 1)[..., None]      # blanc -> crème du badge
        _cache["carre"] = Image.fromarray((a * (1 - t) + np.array(CREME) * t).astype("uint8"))
    return _cache["carre"]

# zones mesurées sur le fichier carré (2048x2048)
ICONE = (554, 591, 1495, 1149)
NOM = (305, 1233, 1741, 1343)
DEVISE = (301, 1407, 1747, 1459)

def _lockup(mode):
    if mode in _cache: return _cache[mode]
    im = _carre()
    if mode == "v":
        out = im.crop((250, 540, 1800, 1510))
    else:
        icon = im.crop(ICONE); nom = im.crop(NOM)
        parts = [nom] + ([im.crop(DEVISE)] if mode == "hd" else [])
        kn = 0.36 * icon.height / nom.height                         # proportions du logo horizontal officiel
        nom = nom.resize((int(nom.width * kn), int(nom.height * kn)), Image.LANCZOS)
        bloc_h = nom.height
        if mode == "hd":
            dv = parts[1]; kd = nom.width / dv.width
            dv = dv.resize((nom.width, int(dv.height * kd)), Image.LANCZOS); bloc_h += int(nom.height * .55) + dv.height
        gap = int(icon.height * .18)
        out = Image.new("RGB", (icon.width + gap + nom.width, icon.height), CREME)
        out.paste(icon, (0, 0)); y = (icon.height - bloc_h) // 2
        out.paste(nom, (icon.width + gap, y))
        if mode == "hd": out.paste(dv, (icon.width + gap, y + nom.height + int(nom.height * .55)))
    _cache[mode] = out
    return out

def badge(h, mode="h", pad=None):
    lk = _lockup(mode); pad = pad if pad is not None else int(h * 0.16)
    ih = h - 2 * pad; k = ih / lk.height
    lk = lk.resize((int(lk.width * k), ih), Image.LANCZOS)
    W = lk.width + 2 * pad + int(h * 0.12)
    b = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, W - 1, h - 1), int(h * 0.22), fill=CREME + (255,))
    b.paste(lk, ((W - lk.width) // 2, pad))
    return b

def negatif(h, devise=True):
    """Logo négatif officiel, fond vert rendu transparent (bords adoucis), hauteur h."""
    key = ("neg", devise)
    if key not in _cache:
        a = np.array(Image.open(NEG).convert("RGB")).astype(float)
        d = np.abs(a - np.array(VERT_LOGO)).sum(axis=2)
        alpha = np.clip(d / 60.0, 0, 1)
        rgb = np.where(alpha[..., None] > 0, (a - np.array(VERT_LOGO) * (1 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-3), 0)
        if not devise: alpha[415:490, 740:2170] = 0                    # devise retirée, icône intacte
        im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype("uint8"), "RGBA")
        im = im.crop((90, 160, 2160, 515))
        _cache[key] = im
    im = _cache[key]; k = h / im.height
    return im.resize((int(im.width * k), h), Image.LANCZOS)

if __name__ == "__main__":
    badge(140).save("/tmp/badge_h.png"); badge(160, "hd").save("/tmp/badge_hd.png"); badge(400, "v").save("/tmp/badge_v.png")
    negatif(200).save("/tmp/negatif.png")
