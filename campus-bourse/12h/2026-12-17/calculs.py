# Société X / Société Y : FICTIVES. Valeur estimée = multiple x bénéfice par action ; marge = (valeur - cours) / valeur.
C=5000
m=lambda v,c:(v-c)/v*100
for n,b,k,c in [("X et Y année 1",400,12,C),("X année 3",625,12,C),("Y année 3",250,12,C),("X cours -20 %",625,12,C*.8),("X cours -20 %, BPA 300",300,12,C*.8),("X multiple 8",625,8,C)]:
    v=b*k; print(f"{n}: BPA {b} x {k} = valeur {v} ; cours {c:.0f} ; marge {m(v,c):.1f} % ; cours/valeur {c/v*100-100:+.1f} % ; PER {c/b:.1f}")
