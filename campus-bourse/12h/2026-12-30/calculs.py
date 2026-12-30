# Autopsie 30/12/2026 — cours réels de fin de mois (mensuel.csv, BOC BRVM) d'une société NON nommée : Oragroup (ORGT)
# Aucun fractionnement ORGT ; seul saut inexpliqué : 29/08/2025 -> 30/09/2025 (après la fin de l'histoire, non utilisé).
import csv
c={r['date']:float(r['cloture']) for r in csv.DictReader(open('../../historique/mensuel.csv'),delimiter=';') if r['symbole']=='ORGT'}
achats=[('20211231',100),('20221130',100),('20230531',100),('20240531',100)]
n=0;inv=0
for d,q in achats:
    p=c[d]
    print(f"{d} cours {p:.0f}  avant achat : valeur {n*p:,.0f} perte {n*p-inv:,.0f}")
    n+=q;inv+=q*p
    print(f"   achète {q} -> {n} actions, investi {inv:,.0f}, prix moyen {inv/n:,.1f}, perte {n*p-inv:,.0f} ({(n*p/inv-1)*100:.1f} %)")
fin='20250228';pf=c[fin]
print("fin",fin,pf,"valeur",n*pf,"perte",n*pf-inv,f"{(n*pf/inv-1)*100:.1f} %","prix moyen",inv/n, "hausse nécessaire pour revenir au prix moyen", f"{(inv/n/pf-1)*100:.1f} %")
print("chute du cours", f"{(pf/c['20211231']-1)*100:.1f} %")
seul=100*(pf-c['20211231']);print("sans rachat : perte",seul,"=",f"{(pf/c['20211231']-1)*100:.1f} %","; montant exposé ×",inv/(100*c['20211231']))
print("perte multipliée par",(n*pf-inv)/seul)
print("argent non engagé si un seul achat :",inv-100*c['20211231'])
