rn21, rn25 = 9.600, 36.520          # Md F, classeur 'Données historiques' BICICI
bnpa21, bnpa25 = 576.18, 2191.20
cp25 = 120.570
div = {2021:518.40, 2022:401.80, 2023:540.90, 2024:830.72, 2025:1157.20}  # nets
c21, c26 = 7400, 28150              # 31/12/2021 (BOC, mensuel.csv) ; 21/12/2026 (BOC, bilan/donnees.json)
c25, c_sept = 19445, 32605
vols = [83,174,110,222,607,1126,46,791,22]
print("RN x", round(rn25/rn21,2), "BNPA x", round(bnpa25/bnpa21,2))
print("ROE 2025", round(rn25/cp25*100,1))
print("cours x", round(c26/c21,2))
print("PER 2021", round(c21/bnpa21,2), "PER 2026", round(c26/bnpa25,2))
print("rdt net", round(div[2021]/c21*100,1), "->", round(div[2025]/c26*100,1))
print("div 2022", round((div[2022]/div[2021]-1)*100,1), "div x", round(div[2025]/div[2021],2))
print("2026 ytd", round((c26/c25-1)*100,1), "vs sept", round((c26/c_sept-1)*100,1))
print("vol moyen", sum(vols)/len(vols))
print("1315*0.88", 1315*0.88)
