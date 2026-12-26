"""Test du crash 26/12/2026 : février-avril 2020, cours de fin de mois BOC (mensuel.csv) ajustés (FRACTIONNEMENTS.csv), hors dividendes."""
import sys, statistics
sys.path.insert(0, "/home/claude/campus-visuels/outils")
import detention
FUNDS={'AAM','ASSET','AURORE','CORIS','FCP','FCPE','PAM','SAPHIR','SICAV','SOAGA','LNBB','BOURSE','CAPITAL','OBLIG','GESTION','VALORIS','AFRICAM','SVOC'}
ser = {k:dict(v) for k,v in detention.series(ajuster=True).items() if k not in FUNDS and k.isalpha() and k.isupper() and len(k)<=6}
D0, D1 = '20200131', '20200430'
chg = {}
for s,v in ser.items():
    if D0 in v and D1 in v:
        seq=[c for d,c in sorted(v.items()) if D0<=d<=D1]
        ok = all(0.66<b/a<1.5 for a,b in zip(seq,seq[1:]))
        chg[s]=(v[D1]/v[D0]-1, ok, v[D0], v[D1], seq)
bad=[s for s,x in chg.items() if not x[1]]
print("titres", len(chg), "exclus (saut non expliqué)", bad)
c = {s:x for s,x in chg.items() if x[1]}
vals = sorted((x[0],s) for s,x in c.items())
n=len(vals); baisses=sum(1 for v,_ in vals if v<0)
moy=statistics.mean(v for v,_ in vals); med=statistics.median(v for v,_ in vals)
print("n",n,"baisses",baisses,"moyenne %.2f%% mediane %.2f%%"%(moy*100,med*100))
print("5 pires", [(s,round(v*100,1),c[s][2],c[s][3]) for v,s in vals[:5]])
print("5 meilleurs", [(s,round(v*100,1),c[s][2],c[s][3]) for v,s in vals[-5:]])
M=1_000_000
pire=vals[0]
print("1 M dans le pire ->", round(M*(1+pire[0])), " 1 M réparti égal ->", round(M*(1+moy)))
# pire mois du panier
dates=sorted({d for v in ser.values() for d in v if D0<=d<=D1})
for a,b in zip(dates,dates[1:]):
    r=[ser[s][b]/ser[s][a]-1 for s in c if a in ser[s] and b in ser[s]]
    print("mois",a,b,"moyenne %.2f%%"%(statistics.mean(r)*100), "n",len(r))
# remontée : premier mois où le titre / le panier retrouve son niveau de fin janvier 2020
alld=sorted({d for v in ser.values() for d in v if d>D1})
s=pire[1]
for d in alld:
    if d in ser[s] and ser[s][d]>=ser[s][D0]: print("retour",s,d,ser[s][d]); break
for d in alld:
    r=[ser[x][d]/ser[x][D0] for x in c if d in ser[x]]
    if statistics.mean(r)>=1: print("retour panier (moyenne des rapports)",d, round(statistics.mean(r),4), len(r)); break
# pays (suffixe du symbole)
def pays(s):
    if s.endswith('BF'): return 'Burkina Faso'
    return {'C':"Côte d'Ivoire",'S':'Sénégal','B':'Bénin','M':'Mali','N':'Niger','T':'Togo'}.get(s[-1],'?')
P={}
for v,s in vals: P.setdefault(pays(s),[]).append(v)
for p,l in P.items(): print(p,len(l),"%.1f%%"%(statistics.mean(l)*100))
