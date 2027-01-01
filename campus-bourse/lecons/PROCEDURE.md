> **VIDÉO COMMENTÉE (01/01/2027, prioritaire sur le reste de ce fichier)** : la leçon se rend avec outils/reel_voix.py (voix D, sous-titres mot par mot,
> icônes animées, fin imposée « Pour consulter la fiche complète… ouvrez un compte gratuit sur campusbourse.com. »). Écris lecons/<NNN>/voix.json sur le modèle
> de lecons/001/voix.json (scènes choc → compteur → icones → texte « LA RÈGLE » → geste ; « dit » = phrases courtes, à l'oral, tutoiement ; pas de scène fin,
> elle est ajoutée d'office ; « controle » pour chaque calcul). Contrôle : `python3 -I outils/reel_voix.py voix.json x --images /tmp/v` + Read de chaque image ;
> rendu `reel_voix.mp4` (35-50 s). Prérequis : pip install --break-system-packages piper-tts onnxruntime num2words. Légende TikTok : « Compte gratuit : lien en bio. »

> **KIT YOUTUBE (01/01/2027, prioritaire)** : après la programmation, prépare et envoie le kit YouTube Shorts de la vidéo selon campus-bourse/youtube/PROCEDURE.md (publication manuelle par l'utilisateur).

# « LA LEÇON DE DISCIPLINE » — TikTok 9h00, lundi au vendredi (décision de l'utilisateur du 31/12/2026)
Remplace « La une du jour » sur TikTok (la une n'est plus publiée nulle part). Outil : outils/reel_lecon.py (docstring). ~20-25 s, thème sombre, logo.
Sujet : TROUVER l'argent à investir et tenir la discipline (budget, épargne, petites fuites, dettes, fonds d'urgence, frais, horizon, régularité,
pertes à éviter, tontine / épargne / bourse : chaque argent à sa place). JAMAIS « faire de l'argent », promesse de gain, revenu complémentaire,
« devenir riche », produit ou opérateur nommé, statistique inventée. Chiffres = calculs simples d'exemple, annoncés « exemple pédagogique », vérifiés
par le champ « controle ». Montants en FCFA réalistes pour l'UEMOA.
File : banque.json (prendre la première leçon dont le numéro n'est pas encore dans ordre.csv) ; quand la banque est épuisée, écrire 10 nouvelles
leçons sur le même modèle (sujets jamais traités), avec controle, et les passer dans outils/anti_repetition.py.
Légende TikTok : accroche (≤ 120 caractères) + « Ton geste du jour en fin de vidéo 👇 Crée ton compte gratuit, lien en bio. » + ligne source
+ « Pas un conseil en investissement. » + ligne vide + #DisciplineFinanciere #Epargne #BRVM #FinanceAfricaine #Investir #UEMOA #fyp
