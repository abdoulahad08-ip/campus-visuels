"""Extrait les cours de clôture des actions d'un Bulletin officiel de la cote (BOC) de la BRVM, converti en texte
avec `pdftotext -layout`.

Usage : python3 -I outils/boc_cours.py <boc.txt> [...]  -> lignes « date;SYMBOLE;cloture;precedent;variation »
Méthode (contrôlée) : sur chaque ligne d'action « [secteur] SYMBOLE  Nom  champs… », les champs sont séparés par 2 espaces
ou plus ; on cherche la paire (cours précédent, cours du jour) dont le rapport donne la variation du jour imprimée
(tolérance 0,03 point). Titre sans cotation (NC/SP) : clôture = cours précédent. Ligne ambiguë ou incohérente : ignorée.
"""
import re, sys, os

SYM = re.compile(r"^\s*(?:[A-Z]{3}\s+)?([A-Z]{3,5}[A-Z0-9]{0,2})\s{1,}(\S.*)$")
NUM = re.compile(r"^-?\d{1,3}(?: \d{3})*(?:[.,]\d+)?$")
ANNUEL, ANNUELS = None, {}
PCT = re.compile(r"^(-?\d+[.,]\d+)\s?%$")

def nombre(s): return float(s.replace(" ", "").replace(",", "."))

def parse_ligne(l):
    m = SYM.match(l)
    if not m: return None
    sym = m.group(1)
    if sym in ("TOTAL", "FIN", "TEL", "BRVM", "SECTEUR") or "." in l.split()[0]: return None
    champs = [c.strip() for c in re.split(r"\s{2,}", m.group(2).strip()) if c.strip()]
    if len(champs) < 3: return None
    nums, pct, pcts, nc = [], None, [], False
    for c in champs[1:]:
        if NUM.match(c): nums.append(nombre(c))
        elif PCT.match(c):
            pcts.append(nombre(PCT.match(c).group(1)))
            if pct is None and not nc: pct = pcts[-1]
        elif c in ("NC", "SP", "SC") and pct is None: pct, nc = "NC", True
    global ANNUEL
    ANNUEL = (pcts[0] if nc else (pcts[1] if len(pcts) > 1 else None)) if pcts else None
    if pct is None or len(nums) < 2: return None
    if pct == "NC":
        prev = nums[0]
        return sym, prev, prev, 0.0
    for i in range(len(nums)):
        for j in range(i + 1, min(i + 4, len(nums))):
            a, b = nums[i], nums[j]
            if a > 0 and b > 0 and abs((b / a - 1) * 100 - pct) < .03 and a >= 1 and b >= 1:
                if pct == 0 and a != b: continue
                return sym, b, a, pct
    return None

def lire(path):
    date = os.path.basename(path)[:8]; vus = {}
    sec = False
    for l in open(path, encoding="utf-8", errors="replace"):
        if re.search(r"OBLIGATIONS|DROITS", l): sec = True       # fin du marché des actions dans le bulletin
        if sec and re.search(r"MARCHE DES ACTIONS|Symbole\s+Titre", l): sec = False
        if sec: continue
        r = parse_ligne(l)
        if r and r[0] not in vus: vus[r[0]] = r; ANNUELS.setdefault(date, {})[r[0]] = ANNUEL
    return date, vus

if __name__ == "__main__":
    for p in sys.argv[1:]:
        d, v = lire(p)
        for s, (sym, c, pr, pc) in sorted(v.items()): print(f"{d};{sym};{c:g};{pr:g};{pc}")
