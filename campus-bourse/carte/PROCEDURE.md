> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

# ⚠️ DEPUIS LE 17/12/2026 : CARROUSEL DE 3 IMAGES, PLUS DE REEL (décision de l'utilisateur le 16/12, « Carrousel seul »)
Cette consigne PRIME sur toute mention de « Reel » ou de reel_carte.mp4 dans la tâche planifiée ou plus bas.
- Rendu : `python3 -I outils/reel_carte.py campus-bourse/bilan/<séance>/donnees.json - --noms campus-bourse/carte/<séance>/noms.json --carrousel campus-bourse/carte/<séance>/carte`
  → carte_1.jpg (la carte + hausses/stables/baisses), carte_2.jpg (où sont allés les capitaux), carte_3.jpg (les extrêmes + essai gratuit).
  1080x1350 (4:5). Mêmes contrôles intégrés. Vérifier les 3 images avec Read (rien ne déborde, noms corrects). Ne pas produire de vidéo.
- Facebook 18h30 : create_post (6b0708a98541f09ecb9f4370), metadata {"facebook":{"type":"post"}}, 3 images dans l'ordre 1-2-3
  (upload_asset par fichier, ou URL raw GitHub ?v=1), altText factuel. Même texte facebook.txt ; ajouter avant la question :
  « 3 images : la carte, l'argent, les extrêmes. »
- TikTok : PLUS DE CARTE SUR TIKTOK depuis le 17/12 (règle des 4 posts par jour, campus-bourse/REGLES_TIKTOK.md). Facebook seulement.
- Pas de LinkedIn. journal.csv : theme « carte-de-la-cote », format « carrousel ».

# LA CARTE DE LA COTE — (ancien) Reel quotidien à 18h30 (validé par l'utilisateur le 10 déc 2026 : « à côté » du bilan)

Produite par la tâche du BILAN (après le Reel de 17h30), avec le MÊME donnees.json vérifié.
Facebook (Reel) + TikTok, jours ouvrables, 18h30 (Africa/Dakar). Pas de LinkedIn.

## 1. Données
- Source unique : campus-bourse/bilan/<séance>/donnees.json (titres[sym, var, valeur], hausses, baisses, stables,
  valeur_transactions_fcfa). Aucun autre chiffre.
- noms.json (dans carte/<séance>/) : {"SYM": "Nom court"} pour les extrêmes (plus forte hausse, plus forte baisse) et
  les 4 titres les plus échangés. Noms repris de bilan.json (hausses_top / baisses_top) ou de la ligne 1 de l'onglet
  'Portefeuille Titres' du classeur, mis en forme courte (ex. « TOTAL SN » → « TotalEnergies SN », « BOA SN » →
  « BOA Sénégal »). Nom incertain : n'en mets pas, le symbole officiel s'affiche.

## 2. Rendu
`python3 -I outils/reel_carte.py campus-bourse/bilan/<séance>/donnees.json campus-bourse/carte/<séance>/reel_carte.mp4 --noms campus-bourse/carte/<séance>/noms.json`
(~22 s, ~30 s de rendu). Contrôles intégrés : somme des montants ≈ total de la séance (±1 %), hausses/baisses/stables
recomptés. Aperçu : ajouter `--images /tmp/carte` puis vérifier avec Read les images 1 (carte) et 2 (capitaux) :
rien ne déborde, noms corrects.

## 3. Textes (carte/<séance>/facebook.txt et tiktok.txt)
Constats uniquement, zéro littérature, jamais de prévision, de statut ou de score de société. Chiffres = ceux du Reel.
Facebook (tutoiement) :
  L1 accroche : « Toute la BRVM du <jour> en une image 🗺️ »
  L2 : « <h> hausses, <s> stables, <b> baisses. »
  L3 : « <N> titres ont reçu <x> % des <montant> échangés : <noms>. »
  L4 : « Aux deux bouts de la carte : <nom> (<var>) et <nom> (<var>). »
  L5 question : « Tu regardes d'abord la couleur ou la taille de la case ? »
  CTA (parcours de conversion du jour) + campusbourse.com, puis la mention finale :
  « Campus Bourse | La référence de l'analyse fondamentale à la BRVM » / « Pas un conseil en investissement. »
TikTok : 1 phrase d'accroche + « Pas un conseil en investissement. » + hashtags (#BRVM #Bourse #InvestirEnAfrique
#UEMOA #CampusBourse #FinanceTikTok), sans signature ni site.

## 4. Publier
create_post Facebook (6b0708a98541f09ecb9f4370, metadata {"facebook":{"type":"reel"}}) et TikTok
(6b022cf8ece6dfde5f4d8545, metadata.tiktok.title = accroche ≤ 90 caractères), vidéo = URL raw GitHub de reel_carte.mp4
(?v=1, réponse 200 vérifiée), dueAt <date>T18:30:00+00:00 (shareNow si passé). Anti-doublon par list_posts.
Limite des 10 posts programmés : attendre 18h30 puis shareNow. Échec du rendu : rien à la place (le bilan est déjà
publié), le signaler. journal.csv : theme « carte-de-la-cote ».
