# Autopsie d'une erreur 23/12/2026 — cours réels de fin de mois (historique/mensuel.csv, BOC), société non nommée (SMBC), pas de fractionnement depuis 2021
import csv
P={r['date']:float(r['cloture']) for r in csv.DictReader(open('../../historique/mensuel.csv'),delimiter=';') if r['symbole']=='SMBC'}
n=50
achat=P['20240830']; vente=P['20250228']
for d in ['20240830','20240930','20241031','20241129','20241231','20250131','20250228','20260227','20260630','20261130']:
    print(d,P[d],round((P[d]/achat-1)*100,1),'%', n*P[d])
print('mise',n*achat,'vente',n*vente,'perte',n*(vente-achat),round((vente/achat-1)*100,1))
print('oct->nov',round((P['20241129']/P['20241031']-1)*100,1))
print('remontee depuis vente fin fev 2026',round((P['20260227']/vente-1)*100,1),'fin nov 2026',round((P['20261130']/vente-1)*100,1))
# diversification : même mise en 5 lignes égales, autres lignes supposées stables (hypothèse)
ligne=n*achat/5; perte_ligne=ligne*(vente/achat-1)
print('ligne',ligne,'perte ligne',round(perte_ligne),'sur total',round(perte_ligne/(n*achat)*100,1),'%')
