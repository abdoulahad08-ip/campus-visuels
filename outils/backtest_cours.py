"""Cours ajustés pour l'onglet « Backtest » du classeur v8 (colonnes C:G = dates de la ligne 7).

Source : Bulletins officiels de la cote (BOC) quotidiens de la BRVM, convertis en texte (pdftotext -layout).
1. Opérations sur titres : le jour où le « cours précédent » imprimé diffère de la clôture de la séance précédente
   (rapport ≥ 1,15 ou ≤ 0,87) = division, regroupement ou attribution gratuite ; rapport = clôture veille ÷ précédent imprimé.
2. Cours ajusté à la date D = clôture brute de D ÷ produit des rapports des opérations postérieures à D
   (base actuelle des actions = base des BNPA de « Données historiques »).

Usage : python3 -I outils/backtest_cours.py <dossier_txt_quotidiens> <sortie.json> AAAAMMJJ [AAAAMMJJ ...]
"""
import sys, os, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boc_cours

NOMS = {"AGL": "SDSC", "BOA BN": "BOAB", "BOA BF": "BOABF", "BOA CI": "BOAC", "BOA ML": "BOAM", "BOA NG": "BOAN",
        "BOA SN": "BOAS", "BERNABE CI": "BNBC", "BICICI": "BICC", "BIIC BN": "BICB", "BRIDGE BANK": "BBGC",
        "CFAO CI": "CFAC", "CIEC": "CIEC", "CORIS BF": "CBIBF", "ECONBANK CI": "ECOC", "ETI": "ETIT", "ERIUM CI": "SIVC",
        "FILTISAC": "FTSC", "LNB": "LNBB", "NEI CEDA": "NEIC", "NESTLE": "NTLC", "NSIA": "NSBC", "ONATEL BF": "ONTBF",
        "ORAGROUP": "ORGT", "ORANGE CI": "ORAC", "PALM CI": "PALC", "SAFCA CI": "SAFC", "SAPH CI": "SPHC",
        "SERVAIR CI": "ABJC", "SETAO CI": "STAC", "SICABLE CI": "CABC", "SITAB": "STBC", "SMB CI": "SMBC", "SGBCI": "SGBC",
        "SIB": "SIBC", "SODECI": "SDCC", "SOGB": "SOGC", "SOLIBRA": "SLBC", "SONATEL": "SNTS", "SUCRIV CI": "SCRC",
        "TOTAL CI": "TTLC", "TOTAL SN": "TTLS", "TRACTAFRIC": "PRSC", "UNILEVER CI": "UNLC", "UNIWAX CI": "UNXC",
        "VIVO": "SHEC", "SICOR": "SICC", "SIEM": "SEMC"}

def charger(dossier):
    jours = {}
    for p in sorted(glob.glob(os.path.join(dossier, "*.txt"))):
        d, v = boc_cours.lire(p); jours[d] = v
    return jours

def operations(jours):
    ev, last = {}, {}
    for d in sorted(jours):
        for s, (sym, c, pr, pc) in jours[d].items():
            if s in last and pr > 0:
                r = last[s][1] / pr
                if r >= 1.15 or r <= 0.87: ev.setdefault(s, []).append({"date": d, "veille": last[s][0], "cloture_veille": last[s][1], "precedent_imprime": pr, "rapport": round(r, 4)})
            last[s] = (d, c)
    return ev

def cours_ajustes(jours, ev, dates):
    out = {}
    for nom, s in NOMS.items():
        row = {}
        for D in dates:
            if D not in jours or s not in jours[D]: row[D] = None; continue
            f = 1.0
            for e in ev.get(s, []):
                if e["date"] > D: f *= e["rapport"]
            row[D] = {"brut": jours[D][s][1], "facteur": round(f, 4), "ajuste": round(jours[D][s][1] / f, 2)}
        out[nom] = {"symbole": s, "cours": row}
    return out

if __name__ == "__main__":
    dossier, sortie, dates = sys.argv[1], sys.argv[2], sys.argv[3:]
    J = charger(dossier); E = operations(J)
    json.dump({"operations": E, "cours": cours_ajustes(J, E, dates), "jours": len(J)}, open(sortie, "w"), ensure_ascii=False, indent=1)
    for s, l in sorted(E.items()):
        for e in l: print(s, e["date"], e["cloture_veille"], "->", e["precedent_imprime"], "rapport", e["rapport"])
