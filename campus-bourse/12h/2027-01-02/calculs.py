"""Test du crash 02/01/2027 : le secteur agro-industriel de la BRVM (PALC, SCRC, SOGC, SPHC : palmier à huile, sucre, hévéa)
du 31/01/2023 au 30/11/2023. Cours de fin de mois BOC (historique/mensuel.csv), ajustés (FRACTIONNEMENTS.csv), hors dividendes.
Résultats nets : classeur 'Données historiques' (états financiers publiés), exercices 2022 et 2023."""
import sys, statistics
sys.path.insert(0, "/home/claude/campus-visuels/outils")
import detention
FUNDS={'AAM','ASSET','AURORE','CORIS','FCP','FCPE','PAM','SAPHIR','SICAV','SOAGA','LNBB','BOURSE','CAPITAL','OBLIG','GESTION','VALORIS','AFRICAM','SVOC'}
ser = {k:dict(v) for k,v in detention.series(ajuster=True).items() if k not in FUNDS and k.isalpha() and k.isupper() and len(k)<=6}
AG=['PALC','SCRC','SOGC','SPHC']
D0, D1 = '20230131', '20231130'
chg={}
for s,v in ser.items():
    if D0 in v and D1 in v:
        seq=[c for d,c in sorted(v.items()) if D0<=d<=D1]
        if all(0.66<b/a<1.5 for a,b in zip(seq,seq[1:])): chg[s]=v[D1]/v[D0]-1
        else: print("exclu (saut non expliqué)", s)
ag=statistics.mean(chg[s] for s in AG)
ot=[x for s,x in chg.items() if s not in AG]
mo=statistics.mean(ot); tout=statistics.mean(chg.values())
print("titres",len(chg),"| agro 4 : %.1f%%"%(ag*100), {s:(ser[s][D0],ser[s][D1],round(chg[s]*100,1)) for s in AG})
print("autres",len(ot),"moyenne %.1f%%"%(mo*100),"en hausse",sum(x>0 for x in ot),"en baisse",sum(x<0 for x in ot))
print("toute la cote %.1f%%"%(tout*100))
M=1_000_000
print("1 M sur les 4 agro ->", round(M*(1+ag)))
print("1 M sur les", len(ot), "autres ->", round(M*(1+mo)))
for p in (0.35,):
    print("portefeuille %d%% agro / reste autres -> %.1f%% -> %d F"%(p*100,(p*ag+(1-p)*mo)*100, round(M*(1+p*ag+(1-p)*mo))))
print("hausse nécessaire pour effacer la baisse agro : +%.0f%%"%((1/(1+ag)-1)*100))
# retour du panier agro
for d in sorted({d for s in AG for d in ser[s] if d>D1}):
    if all(d in ser[s] for s in AG):
        r=statistics.mean(ser[s][d]/ser[s][D0] for s in AG)
        if r>=1: print("retour du panier agro au niveau du 31/01/2023 :", d, round(r,3)); break
# pire mois
ds=sorted(d for d in ser['SPHC'] if D0<=d<=D1)
for a,b in zip(ds,ds[1:]):
    print("mois",b,"agro %.1f%%"%(statistics.mean(ser[s][b]/ser[s][a]-1 for s in AG)*100))
RN={'PALC':(41.69,19.35),'SCRC':(-8.76,-10.32),'SOGC':(15.65,5.27),'SPHC':(16.70,3.63)}
a=sum(x[0] for x in RN.values()); b=sum(x[1] for x in RN.values())
print("résultat net cumulé des 4 (Md F) 2022 -> 2023 : %.2f -> %.2f (%.1f%%)"%(a,b,(b/a-1)*100))
# avec le dividende de l'exercice 2022 (classeur, versé en 2023) ajouté au cours de fin novembre
DIV={'PALC':1213.63,'SCRC':0.0,'SOGC':554.33,'SPHC':294.30}
avec=[(ser[s][D1]+DIV[s])/ser[s][D0]-1 for s in AG]
print("agro avec dividende de l'exercice 2022 : %.1f%%"%(statistics.mean(avec)*100), [round(x*100,1) for x in avec])
