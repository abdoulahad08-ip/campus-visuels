"""« Combien de périodes de détention se sont terminées en gain ? » — affiche par société (1080x1350, thème clair).

Données : cours de clôture de FIN DE MOIS extraits des Bulletins officiels de la cote de la BRVM
(campus-bourse/historique/mensuel.csv : date;SYMBOLE;cloture, construit par `--construire <dossier des BOC .txt>`),
ajustés des divisions du nominal listées dans campus-bourse/historique/FRACTIONNEMENTS.csv (symbole;date;ratio;preuve).
Cours HORS dividendes. Constat historique, jamais une prévision ni une note.

Usage :
  python3 -I outils/detention.py --construire <dossier_txt>          -> mensuel.csv + sauts.csv (sauts > 35 % à vérifier)
  python3 -I outils/detention.py --ajouter <AAAAMMJJ.txt>              -> ajoute un BOC de fin de mois (pdftotext -layout)
  python3 -I outils/detention.py --stats SNTS                        -> JSON des parts de périodes gagnantes
  python3 -I outils/detention.py --affiche SNTS "Sonatel" <sortie.png>
"""
import os, sys, json, glob, csv, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
BASE = os.path.join(HERE, "..", "campus-bourse", "historique")
DUREES = [(1, "1 mois"), (3, "3 mois"), (6, "6 mois"), (12, "1 an"), (24, "2 ans"), (36, "3 ans"), (60, "5 ans"), (84, "7 ans")]
MIN_PERIODES = 12

def construire(dossier):
    import boc_cours
    rows = []
    for p in sorted(glob.glob(os.path.join(dossier, "*.txt"))):
        d, v = boc_cours.lire(p)
        for sym, (s, c, pr, pc) in v.items(): rows.append((d, sym, c))
    os.makedirs(BASE, exist_ok=True)
    with open(os.path.join(BASE, "mensuel.csv"), "w", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["date", "symbole", "cloture"]); w.writerows(rows)
    ser = series(ajuster=False); sauts = []
    for sym, s in ser.items():
        for (d0, a), (d1, b) in zip(s, s[1:]):
            if a > 0 and (b / a > 1.35 or b / a < 1 / 1.35): sauts.append((sym, d0, d1, a, b, round(a / b, 3)))
    with open(os.path.join(BASE, "sauts.csv"), "w", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["symbole", "mois_avant", "mois_apres", "cours_avant", "cours_apres", "rapport"]); w.writerows(sauts)
    print(len(rows), "cours ;", len(ser), "titres ;", len(sauts), "sauts à vérifier")

def ajouter(txt):
    """Ajoute à mensuel.csv les cours d'un BOC de fin de mois (fichier .txt nommé AAAAMMJJ.txt) s'il est plus récent."""
    import boc_cours
    p = os.path.join(BASE, "mensuel.csv"); dates = {r["date"] for r in csv.DictReader(open(p), delimiter=";")}
    d, v = boc_cours.lire(txt)
    if d in dates: print("déjà présent", d); return
    with open(p, "a", newline="") as f:
        w = csv.writer(f, delimiter=";")
        for sym, (s_, c, pr, pc) in v.items(): w.writerow([d, sym, c])
    print("ajouté", d, len(v), "titres")

def fractionnements():
    p = os.path.join(BASE, "FRACTIONNEMENTS.csv"); out = {}
    if os.path.exists(p):
        for r in csv.DictReader(open(p), delimiter=";"): out.setdefault(r["symbole"], []).append((r["date"], float(r["ratio"])))
    return out

def series(ajuster=True):
    ser = {}
    for r in csv.DictReader(open(os.path.join(BASE, "mensuel.csv")), delimiter=";"):
        ser.setdefault(r["symbole"], []).append((r["date"], float(r["cloture"])))
    fr = fractionnements() if ajuster else {}
    for sym in ser:
        s = sorted(ser[sym])
        for d, ratio in fr.get(sym, []):   # cours antérieurs à la division divisés par le ratio
            s = [(dd, c / ratio if dd < d else c) for dd, c in s]
        ser[sym] = s
    return ser

def sauts_restants(sym, seuil=1.6):
    """Variations de plus de 60 % d'une fin de mois à la suivante qui restent après ajustement : à expliquer avant toute affiche."""
    s = series()[sym]
    return [(a[0], b[0], a[1], b[1]) for a, b in zip(s, s[1:]) if a[1] > 0 and (b[1] / a[1] > seuil or b[1] / a[1] < 1 / seuil)]

def stats(sym):
    s = series()[sym]; idx = lambda d: int(d[:4]) * 12 + int(d[4:6]) - 1
    P = {idx(d): c for d, c in s}; n = len(P); res = []   # mois manquants : les périodes qui les touchent sont exclues
    for h, lab in DUREES:
        paires = [(P[m], P[m + h]) for m in P if m + h in P]
        if len(paires) < MIN_PERIODES: continue
        g = sum(b > a for a, b in paires)
        res.append({"mois": h, "label": lab, "periodes": len(paires), "gagnantes": g, "part": 100 * g / len(paires)})
    return {"symbole": sym, "debut": s[0][0], "fin": s[-1][0], "mois": n, "durees": res}

def mois_txt(d):
    M = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    return f"{M[int(d[4:6]) - 1]} {d[:4]}"

def lecture(S):
    D = S["durees"]; p = {r["mois"]: r for r in D}; a, z = D[0], D[-1]
    t = f"Sur {z['label']}, {fr0(z['part'])} % des périodes se sont terminées en gain, contre {fr0(a['part'])} % sur {a['label']}."
    bas = min(D[1:-1], key=lambda r: r["part"]) if len(D) > 2 else None
    if bas and bas["part"] < min(a["part"], z["part"]) + 3 and bas["part"] < z["part"] - 5:
        t += f" Le chemin n'est pas régulier : {fr0(bas['part'])} % seulement sur {bas['label']}."
    ans = S["mois"] / 12
    if ans < 7:
        t += f" Historique court ({ans:.0f} ans) : peu de cycles de marché, à lire avec prudence."
    else:
        t += " Les dividendes, non comptés ici, s'ajoutent à chaque période."
    return t

def fr0(x): return f"{x:.0f}"

def affiche(sym, nom, out):
    from PIL import Image, ImageDraw
    from fiche_societe import F, B, M, MB, NUIT, CARTE, BORD, OR, IV, GRIS, VERT, ROUGE, FORET, TAG, fr, wrap, carte
    from logo import badge
    R = sauts_restants(sym)
    if R: raise SystemExit(f"PAS D'AFFICHE pour {sym} : saut(s) de cours non expliqué(s) {R} (vérifier une division / attribution dans les BOC quotidiens, puis l'ajouter à FRACTIONNEMENTS.csv)")
    S = stats(sym); D = S["durees"]; W, H, m = 1080, 1350, 50
    if len(D) < 4: raise SystemExit(f"PAS D'AFFICHE pour {sym} : historique trop court ({S['mois']} fins de mois)")
    im = Image.new("RGB", (W, H), NUIT); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, 12), fill=FORET); d.rectangle((0, 12, W, 16), fill=OR)
    tag = f"LE COURS DANS LE TEMPS · BRVM · {sym}"
    tw = d.textlength(tag, font=F(B, 20)); d.rounded_rectangle((m, 40, m + tw + 28, 76), 10, fill=FORET)
    d.text((m + 14, 58), tag, font=F(B, 20), fill=NUIT, anchor="lm")
    lg = badge(80); im.paste(lg, (W - m - lg.width, 30), lg); d = ImageDraw.Draw(im, "RGBA")
    fn = 70
    while d.textlength(nom, font=F(MB, fn)) > W - 2 * m - 300: fn -= 2
    d.text((m, 92), nom, font=F(MB, fn), fill=IV)
    y = 92 + fn + 16
    d.text((m, y), "Achat à n'importe quelle fin de mois, revente plus tard :", font=F(M, 24), fill=GRIS)
    d.text((m, y + 34), "combien de périodes de détention se sont terminées en gain ?", font=F(B, 24), fill=OR)
    y += 92
    p = {r["mois"]: r for r in D}; z = D[-1]; ans = (int(S["fin"][:4]) * 12 + int(S["fin"][4:6]) - int(S["debut"][:4]) * 12 - int(S["debut"][4:6])) / 12
    tiles = [("PÉRIODE ÉTUDIÉE", f"{ans:.0f} ans", f"{mois_txt(S['debut'])} à {mois_txt(S['fin'])}")]
    for r in [p.get(1), p.get(12), z]:
        if r: tiles.append((f"SUR {r['label'].upper()}", f"{fr0(r['part'])} %", f"{r['gagnantes']} sur {r['periodes']} en gain"))
    tw_ = (W - 2 * m - 3 * 14) / 4; th = 128
    for i, (lab, val, sub) in enumerate(tiles[:4]):
        x0 = m + i * (tw_ + 14); carte(d, x0, y, x0 + tw_, y + th)
        d.text((x0 + 18, y + 18), lab, font=F(B, 14), fill=GRIS)
        d.text((x0 + 18, y + 42), val, font=F(MB, 40), fill=IV if i == 0 else (VERT if float(val.split()[0]) >= 50 else ROUGE))
        d.text((x0 + 18, y + 96), sub, font=F(M, 15), fill=GRIS)
    y += th + 18
    h = 620; carte(d, m, y, W - m, y + h)
    d.text((m + 26, y + 22), "PART DES PÉRIODES TERMINÉES EN GAIN", font=F(B, 20), fill=IV)
    d.text((m + 26, y + 52), "selon la durée de détention", font=F(M, 17), fill=GRIS)
    PERTE = (244, 214, 208); lx = W - m - 26
    for lab, col in (("En perte ou stable", PERTE), ("En gain", VERT)):
        tl = d.textlength(lab, font=F(M, 16)); d.text((lx, y + 26), lab, font=F(M, 16), fill=GRIS, anchor="ra")
        d.rounded_rectangle((lx - tl - 24, y + 29, lx - tl - 8, y + 45), 4, fill=col); lx -= tl + 44
    gx0, gx1, gy0, gy1 = m + 40, W - m - 30, y + 100, y + h - 74
    n = len(D); slot = (gx1 - gx0) / n; bw = slot * 0.62
    ym = gy1 - (gy1 - gy0) / 2
    for xx in range(int(gx0), int(gx1) + 10, 16): d.line((xx, ym, xx + 8, ym), fill=(14, 42, 35, 120), width=2)
    d.text((m + 8, ym), "50 %", font=F(B, 13), fill=IV, anchor="lm")
    for i, r in enumerate(D):
        cx = gx0 + slot * (i + .5); hg = (gy1 - gy0) * r["part"] / 100
        d.rounded_rectangle((cx - bw / 2, gy0, cx + bw / 2, gy1), 12, fill=PERTE)
        d.rounded_rectangle((cx - bw / 2, gy1 - hg, cx + bw / 2, gy1), 12, fill=VERT)
        if hg < gy1 - gy0 - 12: d.rectangle((cx - bw / 2, gy1 - hg, cx + bw / 2, gy1 - hg + 12), fill=VERT)
        d.text((cx, gy1 - hg + 28), f"{fr0(r['part'])} %", font=F(MB, 21 if r["part"] >= 99.5 else 26), fill=CARTE, anchor="mm")
        d.text((cx, gy1 + 26), r["label"], font=F(B, 20), fill=IV, anchor="mm")
        d.text((cx, gy1 + 52), f"{r['periodes']} pér.", font=F(M, 15), fill=GRIS, anchor="mm")
    y += h + 18
    hb = 150; d.rounded_rectangle((m, y, W - m, y + hb), 24, fill=FORET)
    d.text((m + 28, y + 22), "LA LECTURE CAMPUS BOURSE", font=F(B, 18), fill=OR)
    yy = y + 56
    for ln in wrap(d, lecture(S), F(M, 22), W - 2 * m - 56)[:3]:
        d.text((m + 28, yy), ln, font=F(M, 22), fill=NUIT); yy += 30
    y += hb
    d.text((m, H - 78), TAG, font=F(B, 18), fill=IV)
    d.text((m, H - 50), "Cours de fin de mois ajustés des divisions, hors dividendes. Constat passé, pas une prévision.", font=F(M, 14), fill=GRIS)
    d.text((m, H - 30), "Pas un conseil en investissement.", font=F(M, 14), fill=GRIS)
    d.text((W - m, H - 66), "campusbourse.com", font=F(MB, 24), fill=IV, anchor="rm")
    im.save(out); return S

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "--construire": construire(a[2])
    elif a[1] == "--ajouter": ajouter(a[2])
    elif a[1] == "--stats": print(json.dumps(stats(a[2]), ensure_ascii=False, indent=1))
    elif a[1] == "--affiche": print(json.dumps(affiche(a[2], a[3], a[4]), ensure_ascii=False))
