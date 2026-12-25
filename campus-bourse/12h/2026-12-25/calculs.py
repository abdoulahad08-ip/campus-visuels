# 100 000 FCFA par mois - 25/12/2026. Exemple pédagogique, hypothèses de taux.
# A : verse 100 000 F en fin de mois pendant 5 ans, puis ne verse plus et laisse placé 5 ans.
# B : attend 5 ans, puis verse 100 000 F en fin de mois pendant 5 ans.
# Taux annuels effectifs convertis en taux mensuel équivalent ; avant frais et impôts.
M = 100_000
for r in (0.035, 0.07, 0.10):
    m = (1 + r) ** (1 / 12) - 1
    fv5 = sum(M * (1 + m) ** (60 - k) for k in range(1, 61))
    a10 = fv5 * (1 + r) ** 5
    b10 = fv5
    print(f"{r:.1%}: B (=FV5) {b10:,.0f} | A {a10:,.0f} | ecart {a10-b10:,.0f} | A gains {a10-6e6:,.0f} B gains {b10-6e6:,.0f} ratio {(a10-6e6)/(b10-6e6):.2f}")
