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
