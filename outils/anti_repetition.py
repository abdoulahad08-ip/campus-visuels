"""Garde-fou anti-répétition (22/12/2026, demande de l'utilisateur : « pas de répétition »).
Compare une accroche / un sujet prévu aux publications des N derniers jours (campus-bourse/journal.csv).

Usage : python3 -I outils/anti_repetition.py "<accroche + idée principale du post>" [--jours 14] [--date AAAA-MM-JJ]
Sortie : les 5 publications passées les plus proches avec un score 0-1, puis un VERDICT :
  REPETITION (score >= 0.34)   -> changer d'angle, d'exemple ou d'accroche, puis relancer ;
  A SURVEILLER (0.22 à 0.34)   -> garder seulement si l'angle est clairement nouveau ;
  OK.
Indique aussi les sociétés déjà citées 3 fois ou plus sur les 7 derniers jours (à éviter en vedette aujourd'hui,
sauf la fiche du jour et les constats de séance)."""
import csv, os, re, sys, unicodedata, datetime as dt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = os.path.join(R, "campus-bourse", "journal.csv")
VIDES = set("""le la les un une des du de d l a au aux et ou en sur pour par avec sans ce cet cette ces son sa ses leur leurs
qui que quoi dont est sont ete etre a ont pas plus moins tres tout tous toute toutes il elle ils elles on nous vous tu te ton ta tes
se si ne y mais donc car comme quand jour fois chaque deja aussi brvm campus bourse facebook tiktok linkedin reel post 12h 13h 9h
17h30 18h30 20h 12h30 16h00 13h00 12h00 09h00 texte format image images carrousel video lundi mardi mercredi jeudi vendredi samedi
dimanche decembre novembre janvier societe societes cotee cotees action actions f fcfa md""".split())
SOCIETES = ["sonatel", "orange", "sgbci", "societe generale", "sib", "ecobank", "eti", "nsia", "coris", "boa", "palm", "sitab",
            "solibra", "total", "vivo", "cfao", "servair", "agl", "nei-ceda", "filtisac", "safca", "onatel", "biic", "oragroup",
            "unilever", "nestle", "saph", "sogb", "tractafric", "bernabe", "crown", "movis", "sicable", "uniwax", "setao", "smb",
            "sucrivoire", "bridge bank", "bici", "bank of africa", "sodeci", "loterie"]

def norme(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    return s

def mots(s):
    w = re.findall(r"[a-z0-9%]+", norme(s))
    return {x for x in w if x not in VIDES and len(x) > 2 and not re.fullmatch(r"\d{1,2}", x)}

def main():
    a = sys.argv; txt = a[1]; jours = int(a[a.index("--jours") + 1]) if "--jours" in a else 14
    auj = dt.date.fromisoformat(a[a.index("--date") + 1]) if "--date" in a else dt.date.today()
    rows = []
    for r in csv.DictReader(open(J, encoding="utf-8")):
        try: d = dt.date.fromisoformat(r["date"][:10])
        except Exception: continue
        if 0 <= (auj - d).days <= jours: rows.append((d, r.get("theme", ""), r.get("sujet", "")))
    m = mots(txt); scores = []
    for d, th, su in rows:
        p = mots(su)
        if not p or not m: continue
        s = len(m & p) / min(len(m), len(p)) * .6 + len(m & p) / len(m | p) * .4
        scores.append((round(s, 2), d, th, su))
    scores.sort(reverse=True)
    print(f"{len(rows)} publications sur {jours} jours ; les plus proches :")
    for s, d, th, su in scores[:5]: print(f"  {s:.2f}  {d}  {th}  {su[:130]}")
    top = scores[0][0] if scores else 0
    cnt = {}
    for d, th, su in rows:
        if (auj - d).days <= 7:
            n = norme(su)
            for soc in SOCIETES:
                if re.search(r"\b" + re.escape(soc) + r"\b", n): cnt[soc] = cnt.get(soc, 0) + 1
    vues = sorted([(v, k) for k, v in cnt.items() if v >= 3], reverse=True)
    if vues: print("Sociétés déjà très citées sur 7 jours :", ", ".join(f"{k} ({v})" for v, k in vues))
    usee = bool(re.search(r"\b(5|cinq) (derniers )?exercices\b", norme(txt)))
    if usee:
        deja = sum(1 for d, th, su in rows if (auj - d).days <= 7 and "[5ex]" in su)
        print("FORMULE USÉE « 5 exercices » :", "déjà utilisée cette semaine -> la retirer" if deja else "permise 1 fois cette semaine si c'est le sujet (noter [5ex])")
        if deja: top = max(top, .34)
    print("VERDICT :", "REPETITION" if top >= .34 else "A SURVEILLER" if top >= .22 else "OK", f"(score max {top:.2f})")

if __name__ == "__main__":
    main()
