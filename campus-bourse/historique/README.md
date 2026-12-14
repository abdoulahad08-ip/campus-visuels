# Historique des cours BRVM (fin de mois)

- Source : Bulletins officiels de la cote (BOC) publiés par la BRVM sur www.brvm.org (liste exacte : SOURCES_BOC.txt).
  Téléchargés le 13/12/2026. Aucun mois inventé : les mois absents (2016-09, 2021-05, 2021-08) sont simplement exclus.
- Extraction : outils/boc_cours.py (pdftotext -layout) ; une clôture n'est retenue que si (clôture ÷ cours précédent − 1)
  redonne la variation du jour imprimée dans le bulletin (tolérance 0,03 point).
- mensuel.csv : date;symbole;cloture (cours BRUTS, non ajustés). Cours HORS dividendes.
- sauts.csv : variations de plus de 35 % d'un mois à l'autre, à expliquer avant d'utiliser un titre.
- FRACTIONNEMENTS.csv : divisions du nominal VÉRIFIÉES dans les bulletins quotidiens (le jour où le « cours précédent »
  imprimé diffère de la clôture de la veille ; ratio = clôture de la veille ÷ cours précédent ajusté). Seuls les titres
  dont tous les sauts sont expliqués peuvent avoir une affiche (outils/detention.py).
- Vérifié : Sonatel (SNTS), division par 10 le 26/10/2026 ; série ajustée recoupée avec la variation annuelle imprimée
  au BOC du 30/11/2026 (+37,83 %).

## Onglet « Backtest » (14/12/2026)
- C9:G58 remplis depuis les BOC quotidiens des 29/04/2022, 28/04/2023, 30/04/2024, 30/04/2025, 30/04/2026,
  ajustés sur la base actuelle des actions (= base des BNPA de « Données historiques ») : backtest_cours_ajustes.json.
- Opérations vérifiées dans les BOC quotidiens (avril 2022 → décembre 2026, 1 146 séances) : BOA BF ×2 (28/08/2024),
  BOA ML ×1,5 (28/08/2024), BOA SN ×1,5 (29/08/2024), BOA BN ×2 (03/09/2024), BOA NG ×1,6 (04/09/2024),
  Solibra ÷10 (30/09/2024), BOA CI ×2 (25/10/2024), SIB ×2 (14/11/2024), Sonatel ÷10 (26/10/2026).
- Non ajustés volontairement : Filtisac 26/09/2025 (détachement d'un dividende exceptionnel, pas de changement du
  nombre d'actions) ; Safca laissée vide (augmentation de capital avril-juin 2026, nombre final d'actions inconnu).
- Vides car non cotées à la date : BIIC BN, LNB (avant 2025), Orange CI (2022), Bridge Bank, Coris CI, Coris BN.
- Ligne 63 « BRVM Composite (%) » : la formule lit la ligne 56 (SIEM), pas l'indice. Niveaux officiels du Composite
  aux 5 dates : 220,25 · 198,02 · 220,67 · 287,07 · 403,93.
