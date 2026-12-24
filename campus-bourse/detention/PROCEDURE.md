> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

# Affiche « Le cours dans le temps » — 2e image de la fiche société du jour (validé le 14/12/2026)

1. Données à jour : si la dernière date de campus-bourse/historique/mensuel.csv est antérieure à la dernière fin de mois
   écoulée, télécharger le BOC de cette fin de mois sur www.brvm.org
   (https://www.brvm.org/sites/default/files/boc_AAAAMMJJ_2.pdf, sinon sans « _2 », « _1 », « _3 » ; dernier jour de séance
   du mois), `pdftotext -layout` vers /tmp/AAAAMMJJ.txt, puis `python3 -I outils/detention.py --ajouter /tmp/AAAAMMJJ.txt`.
2. `python3 -I outils/detention.py --affiche <SYMBOLE> "<Nom de la fiche>" campus-bourse/fiches/<SYMBOLE>/detention.png`
   - L'outil REFUSE (message « PAS D'AFFICHE ») si un saut de cours reste inexpliqué ou si l'historique est trop court :
     alors la fiche part SEULE, sans contourner, et on le signale dans le rapport.
   - Vérifier l'image avec Read (rien ne déborde).
3. Publier comme 2e image des posts Facebook et LinkedIn de la fiche (après fiche_fb.png).
   Ajouter une ligne au texte, avant la mention finale :
   Facebook : « 📊 Image 2 : depuis <année de début>, combien de périodes de détention de <Société> se sont terminées en gain (cours hors dividendes). »
   LinkedIn : même phrase au vouvoiement / neutre.
4. Jamais de prévision ni de « probabilité de gain futur » : c'est un constat historique.
