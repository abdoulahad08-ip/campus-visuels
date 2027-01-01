> **VIDÉO COMMENTÉE (01/01/2027, PRIORITAIRE)** : le Reel Facebook de la fiche se rend avec outils/reel_voix.py (modèle validé : fiches/SCRC/voix.json :
> choc, « barres » des résultats ou dividendes par année, « icones » de ce que ça change pour l'actionnaire, « texte » LE PIÈGE ou LA LEÇON, « geste »
> surtitre « TON RÉFLEXE »). Même contrôle des chiffres que fiche.json (« controle »). Vidéo : reel_voix.mp4 au lieu de reel_fiche.mp4. Kit YouTube obligatoire.

> **KIT YOUTUBE (01/01/2027, prioritaire)** : après la programmation, prépare et envoie le kit YouTube Shorts de la vidéo selon campus-bourse/youtube/PROCEDURE.md (publication manuelle par l'utilisateur).

> **30/12/2026 — CTA : modèle unique « 👉 Crée ton compte gratuit et … » (TON.md, section CTA UNIQUE), prioritaire sur tout CTA ci-dessous.**

> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

> ⚠️ DEPUIS LE 18/12/2026 : plus de fiche sur LinkedIn (LinkedIn = 1 post par jour, le Secret du jour à 12h30). La fiche part sur Facebook seulement. Voir campus-bourse/REGLES_TIKTOK.md.

> **15 déc 2026 (décision de l'utilisateur, chiffres de portée à l'appui : Reels ≈ 50 à 240 personnes, posts images ≈ 2) :
> sur FACEBOOK, la fiche part en REEL (outils/reel_fiche.py : `python3 -I outils/reel_fiche.py fiches/<SYM>/fiche.json
> fiches/<SYM>/reel_fiche.mp4 --accroche "<1re ligne de facebook.txt>" --detention fiches/<SYM>/detention.png` ;
> sans --detention si l'affiche est refusée), metadata {"facebook":{"type":"reel"}}, vidéo envoyée par upload_asset
> (URL raw de reel_fiche.mp4). Dans facebook.txt, la ligne de l'image 2 devient « 🎬 À la fin du Reel : … ».
> LINKEDIN garde les 2 images (fiche_fb.png + detention.png). Premier exemple : fiches/CBIBF/reel_fiche.mp4.**

# Fiche société QUOTIDIENNE — Campus Bourse (du lundi au vendredi 16h00, Facebook + LinkedIn)

> **10 déc 2026, décision de l'utilisateur (« les fiches sont bien appréciées », « à partir de demain », « 6 posts par jour ») : UNE FICHE PAR JOUR OUVRABLE dès le vendredi 11 déc 2026, à 16h00 sur Facebook et LinkedIn, à la place du carrousel « post du jour ». Préparée la veille au soir (dimanche → jeudi, 18h07). Ordre et dates : fiches/ordre.csv (colonne date_publication). La version courte TikTok de la fiche du jour part à 09h30 (tâche du post du jour). Le samedi, le carrousel « post du jour » garde Facebook 16h00. Ce qui suit, quand il parle de « jeudi » ou de « semaine », s'entend désormais « chaque jour ouvrable ». Thème du jour : la leçon de la fiche suit le thème de la STRATÉGIE DU 10 DÉC (lundi indicateur expliqué, mardi comparaison, mercredi erreur fréquente, jeudi lecture long terme, vendredi dividendes) quand les chiffres s'y prêtent.**

> **VIRALITÉ (7 déc 2026, demande de l'utilisateur) : applique dans CHAQUE post la section « VIRALITÉ — RÈGLES POUR TOUTES LES PLATEFORMES » en tête de campus-bourse/programme.md** (accroche ≤ 12 mots avec un fait vérifié qui surprend, une seule idée, fin = question à réponse en un mot ou appel au partage / à l'enregistrement, titre TikTok = l'accroche). Dans les gabarits imposés par ta tâche, c'est l'accroche, la 1re diapo et la question qui portent ces règles. L'exactitude et les interdits restent prioritaires.

Décidé le 7 déc 2026 : une fiche par semaine pour les 50 sociétés du classeur, dans l'ordre de campus-bourse/fiches/ordre.csv
(AGL le 10 déc 2026, puis une par jeudi). Le jeudi, la fiche REMPLACE le pilier Facebook + LinkedIn de 16h00 (grille du 9 déc) (la tâche pilier ne fait que TikTok ce jour-là).
Style : THÈME CLAIR (fond ivoire, cartes blanches, texte vert forêt, accents or) — outil outils/fiche_societe.py. Exemple validé : fiches/SDSC/.

## 1. Données (classeur v8 UNIQUEMENT, spreadsheetId 1QjS_sotkJCKsdwQwPIxeZ5Jg9qqexiTc_40vxIVk4K8)
- 'Données historiques' : bloc de la société (colonne A = nom classeur), les 5 derniers exercices complets (ligne avec CA et RN renseignés) :
  B année, C CA/PNB (Md), D résultat net (Md), E BNPA, F dividende/action, G capitaux propres (Md), K nb d'actions, L ROE (%).
  Banques : C = PNB → écrire « Produit net bancaire » au lieu de « Chiffre d'affaires » (adapter les libellés dans fiche.json : champ "libelle_ca").
- Cours : 'Portefeuille Titres' ligne 8 (« Cours actuel »), colonne de la société (ligne 1) ; date = dernière séance saisie (Historique indices A3).
- Capitalisation = cours × nb d'actions. PER = capitalisation ÷ RN du dernier exercice (si RN ≤ 0 : « n.s. »). Rendement = dernier dividende ÷ cours.
- Calculs en Python ; aucun chiffre hors classeur, sauf la DESCRIPTION de la société (activité, actionnaire principal, flottant, date d'introduction) vérifiée
  sur la fiche émetteur brvm.org ou un rapport de la société (jamais affichée comme source).
- Contrôles : 5 exercices présents (sinon fiche sur les exercices disponibles, au moins 3, sinon reporter la société et prendre la suivante) ;
  signaler à l'utilisateur toute valeur suspecte (dividende > BNPA, saut > 80 % d'une année à l'autre, nb d'actions qui change sans raison).

## 2. Contenu
- fiche.json (schéma : docstring de outils/fiche_societe.py) ; « lecture » ≤ 230 caractères : 1 ou 2 constats pédagogiques tirés des chiffres + 1 leçon
  de lecture (jamais acheter/vendre, jamais de prévision). Interdits : statut, score, note, badge, prix sécurisé, valeur intrinsèque, projection, source.
- facebook.txt (tutoiement, 700–1 000 caractères) : accroche résultat/problème (« AGL : un chiffre d'affaires stable… et un bénéfice divisé par 18. »),
  3 à 4 lignes de faits clés, la leçon, « 👉 Retrouve la fiche complète de chaque société cotée sur https://campusbourse.com », une question,
  puis « Campus Bourse | La référence de l'analyse fondamentale à la BRVM » / « Pas un conseil en investissement. » puis signature.txt.
- linkedin.txt : même contenu en vouvoiement, puis les 2 lignes de mention et signature.txt.
- Visuel : `python3 -I outils/fiche_societe.py fiches/<SYMBOLE>/fiche.json fiches/<SYMBOLE>/fiche_fb.png` ; vérifier avec Read (rien ne déborde).

## 3. Publication
- Programmation le jeudi 16h00 (dueAt AAAA-MM-JJT16:00:00+00:00, grille du 9 déc) : Facebook (image, type post) et LinkedIn (image). Anti-doublon list_posts.
- Mettre à jour ordre.csv (statut « programmee » + ids Buffer) et journal.csv (theme « EDU-fiche-societe »).

## Boucle WhatsApp (10 déc 2026)
En plus des posts, écrire whatsapp.txt (≤ 400 caractères : l'accroche de la fiche, UNE question simple qui donne envie de transférer
à son club, https://campusbourse.com, « Pas un conseil en investissement. ») et l'envoyer à l'utilisateur dans le rapport avec
fiche_fb.png : il le publie À LA MAIN sur son statut / canal WhatsApp. Jamais de numéro de téléphone sur la fiche ni dans les posts Buffer.
