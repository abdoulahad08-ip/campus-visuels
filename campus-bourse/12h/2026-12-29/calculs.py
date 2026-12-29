import json
P='/root/.claude/projects/-home-claude-campus-visuels/53f7db76-e1cf-5b7f-a92c-d8f5e412d8bc/tool-results/toolu_01KyfZwaMV2ZywZ9hmddBC1Q.txt'
v=json.load(open(P))['values']; i=v[0].index('PALM CI')
print('classeur PALM CI: date div',v[3][i],'cours actuel (ligne 8)',v[7][i])
f=lambda s: float(s.replace(' ','').replace(',','.'))
# classeur 'Données historiques' lignes 316-320 (2021..2025)
ca  ={2021:195.660,2022:232.710,2023:206.240,2024:172.180,2025:197.630}
rn  ={2021:42.470,2022:41.690,2023:19.350,2024:15.860,2025:15.510}
bnpa={2021:2747.41,2022:2696.96,2023:1251.79,2024:1026.00,2025:1003.00}
dpa ={2021:1236.34,2022:1213.63,2023:563.00,2024:451.45,2025:441.40}
cp  ={2021:109.910,2025:142.640}; dn25=5.355
c28=7550; c21=6990; pic=12795; bas=4650   # BOC 28/12/2026 ; mensuel.csv 31/12/2021, 31/05/2022, 31/01/2025
print('CA var %', round((ca[2025]/ca[2021]-1)*100,1))
print('BNPA var %', round((bnpa[2025]/bnpa[2021]-1)*100,1), 'RN var %', round((rn[2025]/rn[2021]-1)*100,1))
for y in ca: print(y,'marge nette',round(rn[y]/ca[y]*100,2),'distribution',round(dpa[y]/bnpa[y]*100,1))
print('DPA var %', round((dpa[2025]/dpa[2021]-1)*100,1))
print('CP var %', round((cp[2025]/cp[2021]-1)*100,1), 'DN/CP %', round(dn25/cp[2025]*100,1))
print('PER 28/12', round(c28/bnpa[2025],2), 'PER fin 2021', round(c21/bnpa[2021],2))
print('rdt', round(dpa[2025]/c28*100,2))
print('pic->bas %', round((bas/pic-1)*100,1), 'bas->28/12 %', round((c28/bas-1)*100,1), 'pic->28/12', round((c28/pic-1)*100,1))
