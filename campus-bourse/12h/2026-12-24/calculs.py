# Société Z : FICTIVE. Valeur estimée = multiple x bénéfice par action ; marge = (valeur - cours) / valeur.
A, B = 3600, 6000
print(f"hausse du cours : {(B/A-1)*100:.1f} %")
for nom, bpa, k in [("base", 500, 12), ("bénéfice -20 %", 400, 12), ("multiple 10", 500, 10)]:
    v = bpa*k
    for who, c in [("A", A), ("B", B)]:
        m = (v-c)/v*100
        print(f"{nom}: valeur {v} ; {who} cours {c} ; marge {m:.1f} % ; cours/valeur {(c/v-1)*100:+.1f} %")
