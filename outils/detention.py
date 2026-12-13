"""« Combien de périodes de détention se sont terminées en gain ? » — affiche par société (1080x1350, thème clair).

Données : cours de clôture de FIN DE MOIS extraits des Bulletins officiels de la cote de la BRVM
(campus-bourse/historique/mensuel.csv : date;SYMBOLE;cloture, construit par `--construire <dossier des BOC .txt>`),
ajustés des divisions du nominal listées dans campus-bourse/historique/FRACTIONNEMENTS.csv (symbole;date;ratio;preuve).
Cours HORS dividendes. Constat historique, jamais une prévision ni une note.

Usage :
  python3 -I outils/detention.py --construire <dossier_txt>          -> mensuel.csv + sauts.csv (sauts > 35 % à vérifier)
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

def affiche(sym, nom, out):
    from PIL import Image, ImageDraw
    from reel_une import F, B, M, MB, FOND, CARTE, BORD, FORET, OR, GRIS, VERT, ROUGE, TAG, fr
    S = stats(sym); W, H = 1080, 1350
    im = Image.new("RGB", (W, H), FOND); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 60, 470, 112), 26, fill=FORET); d.text((265, 86), "CAMPUS BOURSE · HISTOIRE", font=F(B, 24), fill=OR, anchor="mm")
    d.text((60, 160), nom, font=F(MB, 72), fill=FORET)
    d.text((60, 255), "Combien de périodes de détention", font=F(MB, 44), fill=FORET)
    d.text((60, 310), "se sont terminées en gain ?", font=F(MB, 44), fill=OR)
    d.text((60, 425), "Les dividendes, non comptés ici, s'ajoutent au résultat de chaque période.", font=F(M, 24), fill=GRIS)
    d.text((60, 380), f"Cours de fin de mois, {mois_txt(S['debut'])} à {mois_txt(S['fin'])}, hors dividendes", font=F(M, 26), fill=GRIS)
    D = S["durees"]; n = len(D); x0, x1, yb, yt = 70, W - 70, 1060, 545
    bw = (x1 - x0) / n
    d.line((x0, yb, x1, yb), fill=BORD, width=3)
    for yy in (25, 50, 75, 100):
        y = yb - (yb - yt) * yy / 100; d.line((x0, y, x1, y), fill=(232, 226, 212), width=1)
        d.text((x0 - 8, y), f"{yy}", font=F(M, 18), fill=GRIS, anchor="rm")
    for i, r in enumerate(D):
        cx = x0 + bw * (i + .5); h = (yb - yt) * r["part"] / 100; k = i / max(n - 1, 1)
        col = tuple(int(a + (b - a) * k) for a, b in zip((205, 190, 150), FORET))
        d.rounded_rectangle((cx - bw * .34, yb - h, cx + bw * .34, yb), 10, fill=col)
        d.text((cx, yb - h - 26), f"{fr(r['part'], 0)} %", font=F(MB, 30), fill=FORET, anchor="mm")
        d.text((cx, yb + 32), r["label"], font=F(B, 26), fill=FORET, anchor="mm")
        d.text((cx, yb + 64), f"{r['periodes']} pér.", font=F(M, 20), fill=GRIS, anchor="mm")
    an = next((r for r in D if r["mois"] == 12), D[0])
    d.rounded_rectangle((60, 1150, W - 60, 1222), 22, fill=CARTE, outline=BORD, width=2)
    d.text((W // 2, 1186), f"Sur {an['periodes']} périodes {'d’un an' if an['mois'] == 12 else 'de ' + an['label']}, {an['gagnantes']} se sont terminées en gain.", font=F(B, 30), fill=FORET, anchor="mm")
    d.text((W // 2, 1258), "Constat historique, pas une prévision. Le passé ne garantit pas l'avenir.", font=F(M, 24), fill=GRIS, anchor="mm")
    d.text((W // 2, 1294), TAG, font=F(B, 20), fill=FORET, anchor="mm")
    d.text((W // 2, 1322), "Pas un conseil en investissement.", font=F(M, 20), fill=GRIS, anchor="mm")
    im.save(out); return S

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "--construire": construire(a[2])
    elif a[1] == "--stats": print(json.dumps(stats(a[2]), ensure_ascii=False, indent=1))
    elif a[1] == "--affiche": print(json.dumps(affiche(a[2], a[3], a[4]), ensure_ascii=False))
