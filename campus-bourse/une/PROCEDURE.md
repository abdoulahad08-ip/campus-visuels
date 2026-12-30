> **30/12/2026 — CTA : modèle unique « 👉 Crée ton compte gratuit et … » (TON.md, section CTA UNIQUE), prioritaire sur tout CTA ci-dessous.**

> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

# La une du jour — Campus Bourse (jours ouvrables, 09h00 Dakar : TikTok + Facebook ; plus LinkedIn depuis le 10 déc)
Validée par l'utilisateur le 9 déc 2026. Remplace le « chiffre clé » de 07h45. Exemple validé : campus-bourse/une/exemple-2026-12-08/.
Principe : les 10 titres qui ont le plus bougé à la DERNIÈRE séance, en CONSTATS chiffrés. JAMAIS de prévision, de projection,
d'objectif de cours, de « va monter / baisser », de signal, de statut ou de score. Toutes les règles de campus-bourse/programme.md
(VIRALITÉ, MENTION FINALE, AUCUNE SOURCE CITÉE, Interdits) s'appliquent.

## 1. Données (vérifiées)
- Dernière séance = dernier jour ouvrable avant aujourd'hui avec des cours (lundi → séance du vendredi ; jour férié : la précédente).
- Séries : classeur v8, onglet 'Analyse Technique' (ligne 5 = en-têtes ; une ligne par jour calendaire ; ignorer les lignes vides
  = week-ends/fériés et les lignes identiques à la précédente sur TOUS les titres). Associer les colonnes par NOM d'en-tête.
  Fenêtre « 1 mois » = les 19 dernières séances (20 cours). Si moins de 15 séances pour un titre : l'écarter.
- Contrôle bloquant de la dernière séance : comparer les clôtures du classeur avec campus-bourse/bilan/<date>/donnees.json
  (cours vérifiés sur brvm.org par la tâche bilan) ; à défaut, avec brvm.org (cours-actions/officiel, page de la date). Écart > 0,5 % :
  prendre le cours officiel et le signaler. Rien de vérifiable : ne rien publier et le signaler.
- Calculs en Python : var séance = clôture ÷ clôture précédente − 1 ; v1m = dernière ÷ première de la fenêtre − 1 ; haut/bas = max/min
  de la fenêtre ; vol = moyenne des |variations quotidiennes| de la fenêtre (< 1,5 % calme ; 1,5–2,5 % normale ; > 2,5 % agitée).
- Sélection : les 10 plus fortes variations ABSOLUES de la séance (règle fixe). Égalité : la plus grosse capitalisation d'abord.
- Noms affichés : nom usuel (Bernabé CI, Oragroup, BIIC Bénin, BICI CI, Nestlé CI, Sonatel, Orange CI…), jamais le symbole seul.

## 2. Visuel
campus-bourse/une/AAAA-MM-JJ/une.json (schéma : docstring de outils/une_du_jour.py ; date_txt = « Séance du <jour> <J> <mois> <AAAA> »)
→ `python3 -I outils/une_du_jour.py <une.json> <dossier>` → une_fb.png + une_tt.jpg. Vérifier avec Read : rien ne déborde.

## 2 bis. REEL (validé le 10 déc 2026 ; exemple : campus-bourse/une/2026-12-10/reel_une.mp4)
`python3 -I outils/reel_une.py <une.json> <dossier>/reel_une.mp4` (~26 s, 1080x1920, musique). Contrôle : `--images /tmp/u` puis Read
des 7 images (rien ne déborde, chiffres = une.json) ; ffprobe : ~26 s, une piste audio. L'accroche du Reel est calculée par l'outil :
l'accroche des textes doit porter sur le MÊME titre et les mêmes chiffres. Échec du rendu : publier une_fb.png / une_tt.jpg à la place.

## 2 ter. LE THERMOMÈTRE BRVM (validé le 10 déc 2026 ; méthode : campus-bourse/thermometre/METHODE.md)
- series.json = {"date_txt", "hausses", "baisses", "stables" (de bilan/<séance>/donnees.json), "series": {<société>: 20 derniers cours
  OFFICIELS}} pour TOUTES les sociétés suivies (mêmes séries corrigées que pour la sélection ; lignes du classeur fausses remplacées
  par les cours officiels). `python3 -I outils/thermometre.py --calcul series.json > campus-bourse/thermometre/AAAA-MM-JJ/thermo.json`
  (date = la séance), puis `python3 -I outils/thermometre.py <thermo.json> <même dossier>/thermometre.png` (Read : vérifier).
- Ajouter "thermo" (le contenu de thermo.json) à une.json AVANT le rendu du Reel : la scène Thermomètre s'ajoute avant la fin.
- Ajouter une ligne à campus-bourse/thermometre/historique.csv (créer l'en-tête si absent) :
  seance,score,zone,above,largeur,position,hl,n_above,n,nh,nl,vol (2 décimales).
- Textes : une phrase sur le Thermomètre dans facebook.txt (« Le Thermomètre BRVM est à 51/100 : tiède. »), jamais présenté comme un signal.
- VENDREDI : envoyer en plus à l'utilisateur thermometre.png + les valeurs de la semaine (historique.csv) avec un texte WhatsApp
  (≤ 400 caractères, une question qui donne envie de transférer, campusbourse.com, « Pas un conseil en investissement. ») à publier à la main.

## 3. Textes (règles VIRALITÉ)
- Accroche = UN constat vérifié et surprenant tiré du tableau (ex. validé : « AGL : +6,17 % mardi… mais −10,9 % sur un mois. »).
- facebook.txt (tutoiement, 500–900 caractères) : accroche · « La une du jour : les 10 titres qui ont le plus bougé à la séance du … » ·
  1 constat d'ensemble chiffré (ex. « 8 sur 10 restent en baisse sur un mois ») · « Ce sont des constats sur les cours, pas des
  prévisions. Pour juger une société, il faut aussi ses comptes : la fiche de chaque société cotée est sur Campus Bourse. » · 1 question
  · « Essaie Campus Bourse gratuitement pendant 7 jours : https://campusbourse.com » · mention finale (2 lignes) · 5 hashtags.
- linkedin.txt : même contenu au vouvoiement, mention finale, puis le contenu de campus-bourse/signature.txt.
- tiktok.txt : accroche + « Les 10 qui ont le plus bougé 👉 » + question + « Pas un conseil en investissement. » + 5–6 hashtags
  (#BRVM #Bourse #InvestirEnAfrique #EducationFinanciere #CampusBourse #fyp). metadata.tiktok.title = l'accroche (sans emoji).

## 4. Publication (Buffer, 09h00)
git add/commit/push ; URL raw (?v=1) = 200. create_post (schedulingType « automatic », mode « customScheduled »,
dueAt « AAAA-MM-JJT09:00:00+00:00 », ou « shareNow » si 09h00 est passé, jamais après 10h00 sans le signaler) :
TikTok 6b022cf8ece6dfde5f4d8545 (vidéo reel_une.mp4) · Facebook 6b0708a98541f09ecb9f4370 (metadata {"facebook":{"type":"reel"}},
vidéo reel_une.mp4) (LinkedIn : plus de La une depuis le 10 déc 2026, stratégie 5 à 7 posts LinkedIn par semaine.) Asset : [{"video":{"url": <raw reel_une.mp4?v=1>}}].
Repli si le Reel a échoué : images une_tt.jpg (TikTok) / une_fb.png (Facebook type « post », LinkedIn). Anti-doublon par list_posts du jour (texte commençant pareil).
Limite de 10 posts programmés : attendre 09h00 puis « shareNow ». journal.csv : theme « UNE-du-jour », ids Buffer séparés par « | ».
