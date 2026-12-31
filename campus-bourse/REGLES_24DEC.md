# ARBITRAGES DE L'UTILISATEUR DU 24/12/2026 — PRIMENT SUR TOUTE RÈGLE ANTÉRIEURE CONTRAIRE (fichiers ET texte des tâches planifiées)

## 1. SOURCES : CITÉES pour tout contenu factuel (remplace « aucune source citée » du 27 nov.)
Une ligne courte, en bas du carrousel / du visuel ou à la fin de la légende, avant la mention finale :
- Données de marché : « Source : BRVM, séance du JJ/MM/AAAA. »
- Comptes des sociétés : « Source : états financiers publiés par <Société>, exercice AAAA. » (ou « … des sociétés » si plusieurs)
- Actualités : « Source : <média ou organisme d'origine>, JJ/MM/AAAA. »
- Analyse Campus Bourse : « Analyse Campus Bourse au JJ/MM/AAAA (méthode : campusbourse.com/methode). »
- Exemple fictif : « Exemple pédagogique fictif. »
Jamais de lien vers un site tiers dans le post (le nom suffit). TikTok : la ligne source va dans la légende, avant « Pas un conseil en investissement. ».
On ne cite que la source réellement utilisée et vérifiée. journal.csv garde aussi [src: …].

## 2. DÉCISIONS CAMPUS BOURSE SUR UNE SOCIÉTÉ NOMMÉE : autorisées UNIQUEMENT dans le cadre strict suivant
Une décision (ACHETABLE, ATTENDRE, SURVEILLER, À ÉVITER), un score, une valeur centrale ou un prix d'achat sécurisé peuvent être MONTRÉS
comme le résultat de la méthode, jamais comme un conseil. Obligatoire dans le même post :
- la date de l'analyse (« Lecture Campus Bourse au JJ/MM/AAAA ») ;
- les critères qui mènent au résultat (ex. « cours 36 900 F > valeur centrale 22 968 F → ATTENDRE ») ;
- le lien vers la méthode (campusbourse.com/methode) ;
- « Résultat d'une méthode, pas une recommandation personnalisée. Pas un conseil en investissement. »
Interdits maintenus : « achetez / vendez », « aubaine », « bonne affaire », toute promesse ou estimation de gain, toute prévision de cours,
la performance passée de la méthode, du backtest ou du Portefeuille de Fer, sortir une décision de son contexte de valorisation.
Chiffres = ceux affichés par le site/classeur à la date indiquée, jamais recalculés à la main.
DÉPLOIEMENT : uniquement dans les formats qui le prévoient explicitement (à créer dans le calendrier éditorial, livrables 4-5).
Tant qu'une procédure ne le prévoit pas, sa règle « jamais de statut / score » reste appliquée.
Note de prudence : faire relire ce cadre par une personne compétente en réglementation AMF-UMOA dès que possible.

## 3. OBJECTIFS À 90 JOURS : 3 niveaux (voir objectifs.md) — minimum 500 / 50, cible 1 500 / 150, ambition officielle 5 000 / 500.

## 4. ÉCRANS EN VIDÉO : tous les écrans réels utiles (Décider, fiche, Comparer, Top BRVM, valorisation, dividendes, données historiques,
projections, portefeuille, Académie, lexique, tableau de bord), une fonctionnalité par vidéo, données réelles et datées, jamais d'écran admin
ni de donnée personnelle. Une capture qui montre une décision suit la règle 2. Captures fournies par l'utilisateur (compte Premium) dans captures/premium-2026-12-24/ : lire CATALOGUE.md (ce qui est utilisable et ce qu'il faut masquer) avant tout usage.

## 5. COMPTE GRATUIT : modèle Freemium permanent + essai Premium 7 jours (décision produit, à mettre en œuvre dans le site par l'utilisateur).

## 6. DURÉE DE L'ESSAI GRATUIT : RÉGLABLE (décision de l'utilisateur, 24/12/2026)
La durée est réglée dans /admin du site (0 à 30 jours, 7 par défaut ; 0 = pas d'essai, compte gratuit).
SOURCE UNIQUE côté contenus : campus-bourse/ESSAI_JOURS.txt (un entier). Les outils de visuels la lisent via outils/essai.py.
Dans TOUS les textes : ne jamais écrire « 7 jours » en dur pour l'essai ; écrire la valeur du fichier (« 1 jour » au singulier).
À 0 : ne plus parler d'essai ; CTA « Créer mon accès gratuit » ; la page Premium reste la seule voie payante.
Mise à jour du fichier : la tâche du dimanche lit le réglage du site en LECTURE SEULE (Lovable query_database, SELECT sur la table de
réglages, jamais d'écriture) dès qu'il existe, et met à jour ESSAI_JOURS.txt ; l'utilisateur peut aussi donner la nouvelle valeur.
Un post déjà programmé avec l'ancienne durée est signalé à l'utilisateur (pas modifié d'office).

## 7. RENDEMENT ANNUEL DE LA MÉTHODE : ABANDONNÉ (décision de l'utilisateur, 25/12/2026)
Aucun chiffre du type « la méthode rapporte X % par an », ni en publication, ni en projet de fonctionnalité. Idée close : ne pas la reproposer.
Restent autorisés : rendement en dividendes d'une société (faits publiés, sourcés, datés) ; coût des frais sur exemple fictif ; machine à remonter le temps (cours passés réels, « pas un résultat de la méthode »).

## 8. NOUVEAUX PRIX (décision de l'utilisateur du 30/12/2026) — REMPLACENT 4 900 / 49 000 PARTOUT
2 900 FCFA par mois (Pass 30 jours) · 29 000 FCFA par an (Pass 365 jours), « soit 2 mois offerts par rapport au mensuel » (12 × 2 900 = 34 800 ; économie 5 800 = 2 mois).
Paiement unique, sans reconduction automatique. Aucune autre remise. Tout texte, visuel ou prompt qui cite 4 900 ou 49 000 est périmé.

## 9. PLUS AUCUN POST SUR NOTRE MÉTHODE (décision de l'utilisateur, 31/12/2026) — REMPLACE le format « La méthode en action » (§2)
On ne publie plus de contenu dont le sujet est la méthode Campus Bourse : ni ses critères, ni comment elle note ou décide, ni la « vérification avant décision »,
ni le moteur, ni le test historique, ni les décisions/scores de sociétés nommées comme sujet d'un post. Le format « La méthode en action » est ARRÊTÉ.
Restent permis : les faits de marché et des sociétés (sources citées), l'éducation (Secrets, leçons, dividendes), les démos des FONCTIONNALITÉS
(ce que l'outil permet de faire), avec les zones de décision masquées comme avant. Le lien campusbourse.com/methode n'est plus cité dans les posts.
Le mot « méthode » ne sert plus de titre de diapo (le Secret dit « Vérifie-le toi-même »).
Ce qui a plu (31/12/2026) : la fiche Vivo Energy CI (dividende ×3 en 4 ans, BNPA ×2,6, part versée 76 % → 89 %) : modèle à reproduire = une société, une évolution chiffrée surprenante sur 5 ans, une leçon de lecture.
