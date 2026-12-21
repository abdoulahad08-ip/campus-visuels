# Filtisac CI, comptes certifiés 2023-2025 (milliers de FCFA)
ca23,ca24,ca25=38214973,30694517,32108628; rn23,rn24,rn25=3075972,18595275,465981
rex24,fin24,hao24,imp24=-882181,5222667,18862687,-4607897
dist=28216936800; dont_div=18616936800; prime=9600000000; actions=14103740
print("CA 2024 %.1f %% | CA 2025 %+.1f %%"%((ca24/ca23-1)*100,(ca25/ca24-1)*100))
print("RN 2024/2023 x%.2f | RN 2025 %.1f %%"%(rn24/rn23,(rn25/rn24-1)*100))
print("somme décomposition 2024",rex24+fin24+hao24+imp24,"attendu",rn24)
assert abs(rex24+fin24+hao24+imp24-rn24)<=2 and dont_div+prime==dist
print("distribué/bénéfice 2024 %.1f %% | brut par action %.2f"%(dist/rn24/1000*100,dist/actions))
print("net pers. physique",round(1320*.88+680.67*.83,2),"classeur 1 726,55")
