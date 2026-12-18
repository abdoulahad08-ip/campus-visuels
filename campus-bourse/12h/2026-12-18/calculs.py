# 100 000 FCFA par mois : versements en fin de mois, taux annuels effectifs convertis en taux mensuel equivalent.
# Avant frais de courtage, droits de garde et impots. Exemple pedagogique.
P = 100_000
for ans in (5, 10, 20):
    n = 12 * ans
    verse = P * n
    print(f"--- {ans} ans : verse {verse:,.0f}")
    for r in (0.0, 0.035, 0.07, 0.10):
        m = (1 + r) ** (1/12) - 1
        fv = P * n if m == 0 else P * ((1 + m) ** n - 1) / m
        print(f"  {r*100:4.1f} % : {fv:,.0f}  (dont gains {fv-verse:,.0f}, {100*(fv-verse)/verse:.1f} % du verse)")
# Annee 10 a 10 % : gains de la seule 10e annee vs versements de l'annee
m = 1.10 ** (1/12) - 1
fv9 = P * ((1+m)**108 - 1)/m; fv10 = P*((1+m)**120 - 1)/m
print("gain annee 10 a 10%:", round(fv10 - fv9 - 1_200_000))
# Attendre 5 ans : commencer 5 ans plus tard, meme horizon 10 ans
