> **VIDÉO COMMENTÉE (01/01/2027, PRIORITAIRE)** : la vidéo du bilan (Reel Facebook + TikTok 17h30, LinkedIn le vendredi) se rend avec
> outils/reel_voix.py : choc (le fait le plus surprenant de la séance), « compteur » ou « barres » (hausses/baisses, concentration des échanges),
> « texte » LA LEÇON, « geste » ; chiffres = donnees.json vérifié. Vidéo : bilan_voix.mp4 au lieu de bilan_video.mp4. PAS de kit YouTube (contenu daté).

> **30/12/2026 — CTA : modèle unique « 👉 Crée ton compte gratuit et … » (TON.md, section CTA UNIQUE), prioritaire sur tout CTA ci-dessous.**

> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

# Bilan de séance BRVM — Campus Bourse (jours ouvrables, Facebook + LinkedIn à 17h30 Dakar (grille du 9 déc))
Créé le 3 déc 2026 à la demande de l'utilisateur. Format inspiré des bilans de séance de la place, mais AU SERVICE DE CAMPUS BOURSE :
chaque bilan explique la séance (valeur d'abord) puis montre en quoi Campus Bourse aide à la lire (solution). Tout en français.

## 1. Données (officielles uniquement, vérifiées)
- Cours et variations de toutes les actions : pages brvm.org « cours-actions » (officiel, puis investisseurs ; fr, puis en, puis pt), la première
  dont la date affichée = aujourd'hui et séance close. Prends le tableau Actions COMPLET : symbole, nom, cours clôture, variation %, et si présents
  volume (titres) et valeur échangée (FCFA). Recoupe avec le classeur v8 (Google Sheets 1QjS_sotkJCKsdwQwPIxeZ5Jg9qqexiTc_40vxIVk4K8,
  'Portefeuille Titres'!B8:AU8 = clôtures du jour écrites à 16h15) : écart > 0,5 % sur un titre = relis la page, sinon écarte ce titre et signale-le.
- BRVM Composite : niveau et variation du jour = 'Historique indices' (colonne B, dernière ligne = aujourd'hui, saisie à 16h35 et contrôlée) ;
  si la ligne du jour manque, page brvm.org « indices ». Variation en points = niveau − niveau de la veille. Série du graphique = les 20 dernières
  clôtures de la colonne B (ou toutes s'il y en a moins).
- Valeur totale des transactions du jour : bloc « Activités du marché » de brvm.org (« Valeur des transactions »).
- Capitalisations par société (pour les contributions) : page brvm.org des capitalisations (cherche-la avec WebSearch « brvm.org capitalisation
  actions » si l'URL n'est pas connue). Contribution estimée d'un titre (points) = niveau Composite de la veille × (capitalisation de la veille du titre
  ÷ capitalisation totale de la veille) × variation du titre. Capitalisation de la veille = capitalisation du jour ÷ (1 + variation). Contrôle :
  la somme des contributions doit approcher la variation en points de l'indice (± 15 %) ; sinon N'AFFICHE PAS le bloc contributions.
- Si les contributions ne sont pas calculables : bloc « focus » à la place (titre « LES POIDS LOURDS DE LA COTE », variation du jour de
  SNTS Sonatel, ORAC Orange CI, SGBC SGBCI, ECOC Ecobank CI), pour que le visuel reste complet.
- Les tableaux brvm.org peuvent mélanger cours et variations : la VARIATION officielle fait foi, le cours retenu = classeur v8 (ligne 8),
  et chaque variation recalculée doit égaler la variation officielle (± 0,06). Exemple vérifié : campus-bourse/bilan/2026-12-03/.
- Historique local (pour les moyennes 20 séances) : ajoute chaque jour une ligne à campus-bourse/bilan/historique.csv
  (date,composite,var_pct,valeur_transactions_fcfa,hausses,baisses,stables) et les volumes/valeurs par titre à campus-bourse/bilan/volumes.csv
  (date,symbole,volume,valeur_fcfa). « ×N la moyenne 20 séances » (total ou par titre) seulement quand 20 séances sont enregistrées ; avant, ne l'écris pas.
- Tous les calculs en Python. Aucun chiffre estimé à la main, aucun chiffre d'un autre site.

## 2. Contenu
- Hausses / baisses / stables : comptage sur tous les titres du tableau. 3 plus fortes hausses et 3 plus fortes baisses (cours, valeur échangée si connue).
- Titre de l'image (≤ 6 mots) et ACCROCHE du texte (en MAJUSCULES, 1–2 lignes) = le fait marquant de la séance, formulé comme un résultat
  (ex. « BRVM : +2,49 % EN UNE SÉANCE ! MAIS UNE SEULE VALEUR EXPLIQUE PLUS DE LA MOITIÉ DU REBOND. »).
- LA LECTURE CAMPUS BOURSE : 1 ou 2 constats pédagogiques tirés des chiffres (concentration de la hausse sur un titre, hausse/baisse sur volume
  inhabituel, écart entre l'indice et la majorité des titres, titres peu liquides…) + « La leçon : … ». Jamais de prévision, jamais d'achat/vente.
- LA SOLUTION CAMPUS BOURSE : relie le constat à UNE fonctionnalité réelle (campus-bourse/programme.md) :
  baromètre du marché (titres en survente, près du plus bas / plus haut), analyse technique (RSI, Bollinger, volatilité, supports/résistances),
  fiche société (ROE, PER, taux de distribution, historique des comptes), comparateur, alerte de concentration 35 %, liste de suivi.
  Puis le CTA : « Commence gratuitement : ouvre la fiche d'une société que tu suis → https://campusbourse.com » (LinkedIn : vouvoiement).
- Conformité (bloquant) : aucune source citée (ni brvm.org, ni autre site, ni « Données : … ») ; aucun statut (Acheter/Surveiller/Attendre/Éviter),
  score, note, badge, prix sécurisé ou projection pour une société nommée ; aucune performance passée de la méthode ; pas de « temps réel » ;
  pas de performance depuis le 1er janvier ; pas de téléphone. Les sociétés sont citées pour des FAITS de séance uniquement.

## 3. Textes
facebook.txt (tutoiement, 900–1 500 caractères, 1 seul lien) et linkedin.txt (vouvoiement), même structure :
ACCROCHE EN MAJUSCULES
Paragraphe : la séance en 2 phrases (Composite, %, points ; fait marquant).
UNE SÉANCE À DOMINANTE HAUSSIÈRE / BAISSIÈRE / ÉQUILIBRÉE
Sur les N valeurs cotées : X hausses ; Y baisses ; Z stables.
Les principales hausses : 3 lignes « Nom : +x,xx % ». Les principales baisses : 3 lignes.
Les transactions atteignent … FCFA (« soit N fois la moyenne des 20 dernières séances » seulement si disponible).
LA LECTURE CAMPUS BOURSE : <titre court>
1–2 paragraphes de constats + « La leçon : … ».
LA SOLUTION CAMPUS BOURSE
2–3 phrases sur la fonctionnalité qui aide à faire cette lecture soi-même, puis le CTA.
Juste avant le CTA : 1 question à réponse en un mot (règles VIRALITÉ de programme.md). L'accroche suit aussi ces règles (fait surprenant vérifié).
Campus Bourse | La référence de l'analyse fondamentale à la BRVM
Information et éducation financière. Pas un conseil en investissement.
#BRVM #Bourse #AnalyseBoursière #EducationFinanciere #InvestirEnAfrique #CampusBourse

## 4. Visuel
campus-bourse/bilan/AAAA-MM-JJ/bilan.json (schéma : docstring de outils/bilan_seance.py ; « lecture » ≤ 200 caractères, « solution » ≤ 110
caractères commençant par « Sur Campus Bourse, … ») → `python3 -I outils/bilan_seance.py <bilan.json> <dossier>/bilan.png`.
Vérifie avec Read : rien ne déborde (le script affiche « ATTENTION » sinon), chiffres identiques au texte.
Exemple de référence : campus-bourse/bilan/exemple-2026-12-02/ (chiffres d'exemple, ne pas republier).

## 5. Publication (Buffer, organisation 6638d32f44a7f39c6aca3fc7)
- Anti-doublon : list_posts du jour sur Facebook (6b0708a98541f09ecb9f4370) et LinkedIn (6b022cbaece6dfde5f4d7f8b) ; si un post commençant par
  la même accroche existe, ne le recrée pas.
- git add/commit/push (git -c user.name="Campus des Bâtisseurs" -c user.email="noreply@anthropic.com" commit -m "Bilan de séance AAAA-MM-JJ") ;
  vérifie que l'URL raw de bilan.png (?v=1) répond 200.
- create_post Facebook : schedulingType « automatic », mode « customScheduled », dueAt « AAAA-MM-JJT17:30:00+00:00 » (grille du 9 déc ; si déjà passé : « shareNow », jamais après 17h45 sans le signaler),
  text = facebook.txt, metadata {"facebook":{"type":"post"}}, assets = [image bilan.png, altText = accroche sans emoji].
- create_post LinkedIn : même heure, text = linkedin.txt, assets = même image. Pas de firstComment.
- Limite de 10 posts programmés atteinte : attends 17h30 puis « shareNow ». Autre erreur : n'invente pas de contournement, envoie textes + image + erreur.
- journal.csv : 2 lignes (date, theme « EDU-bilan-seance », sujet = accroche + réseau + [soncas: S], id Buffer) ; commit/push.

## 5 quater. VENDREDI : BILAN DE LA SEMAINE EN PLUS (10 déc 2026)
Le vendredi, ajouter aux textes et à la scène « lecture » de la vidéo le bilan de la semaine : Composite du vendredi précédent → ce
vendredi (variation en points et en %, depuis 'Historique indices' du classeur ou les bilans de la semaine), et la plus forte hausse
et la plus forte baisse de la semaine si elles sont calculables à partir de historique.csv / Analyse Technique. Constats uniquement.

## 5 ter. FORMATS DU 10 DÉC 2026 (PRIORITAIRE sur §5 et §5 bis pour la publication)
Facebook : UNIQUEMENT le Reel (vidéo bilan_video.mp4, metadata {"facebook":{"type":"reel"}}) à 17h30, avec le texte facebook.txt
(plus de post image du bilan, plus de Reel séparé à 17h35). LinkedIn : UNIQUEMENT LE VENDREDI, la VIDÉO bilan_video.mp4 à 17h30 avec linkedin.txt
(bilan de la semaine) ; les autres jours, rien sur LinkedIn (stratégie du 10 déc : 5 à 7 posts LinkedIn par semaine). TikTok : la vidéo à 17h30 (légende TikTok). bilan.png reste produit (rapport, repli) : si la vidéo échoue, publier bilan.png
sur Facebook (type « post ») et LinkedIn à sa place et le signaler. Le Reel est en thème CLAIR par défaut (outils/video_bilan.py).

## 5 bis. Vidéo du bilan (TikTok + Reel Facebook, chaque jour ouvrable, avec le bilan de 17h30) — validée le 7 déc 2026
- Ajoute d'abord à bilan.json « accroche_video » : ≤ 60 caractères, LE fait vérifié le plus surprenant de la séance (règles VIRALITÉ de
  programme.md), affiché seul pendant les 2 premières secondes. Ex. validé du 7 déc : « +7,50 % en une séance… sur 6 titres échangés ».
- Rendu : `python3 -I outils/video_bilan.py <dossier>/bilan.json <dossier>/bilan_video.mp4` (1080×1920, ≈ 29 s, 30 i/s, avec musique douce ORIGINALE générée par outils/musique_douce.py, libre de droits, variante selon le jour ; jamais de musique téléchargée).
  Prérequis : ffmpeg, Pillow, numpy (installe-les s'ils manquent : apt-get install -y ffmpeg ; pip install --break-system-packages pillow numpy).
  Contrôle : `python3 -I outils/video_bilan.py <bilan.json> /tmp/apercu --images` puis Read des images clés : rien ne déborde, aucun nombre coupé,
  chiffres identiques au bilan.png et aux textes. Vérifie avec ffprobe : durée ≈ 29 s, 1080×1920, une piste audio aac. En cas d'échec du rendu : publie le bilan
  image quand même, ne publie pas de vidéo et signale l'erreur.
- git add/commit/push de bilan_video.mp4 ; l'URL raw (?v=1) doit répondre 200.
- Anti-doublon : list_posts du jour sur TikTok (6b022cf8ece6dfde5f4d8545) et Facebook (vidéo reel déjà présente ?).
- create_post TikTok : channelId 6b022cf8ece6dfde5f4d8545, schedulingType « automatic », même mode/dueAt que le bilan (17h30, ou « shareNow »),
  assets [{"video":{"url": <raw bilan_video.mp4?v=1>}}], metadata {"tiktok":{"title": <accroche_video>}},
  text = l'accroche_video + 1 phrase (variation du Composite) + 1 question à réponse en un mot + ligne vide + « Pas un conseil en investissement. » + ligne vide
  + #BRVM #Bourse #InvestirEnAfrique #EducationFinanciere #Argent #CampusBourse. Pas de site, pas de signature (règle TikTok).
- create_post Facebook Reel : channelId 6b0708a98541f09ecb9f4370, metadata {"facebook":{"type":"reel"}}, même vidéo, dueAt = 17h35
  (ou « shareNow »), text COURT en tutoiement (modèle validé le 7 déc) : accroche_video en 1re ligne ; Composite + hausses/baisses/stables + capitaux ;
  « La leçon : … » ; 1 question à réponse en un mot ; « 👉 Commence gratuitement sur https://campusbourse.com » ; les 2 lignes de mention finale du bilan ; les 6 hashtags.
- Limite de 10 posts programmés : attends l'heure puis « shareNow ». journal.csv : theme « EDU-bilan-video », 2 lignes (TikTok, Facebook Reel).

## 6. « Chiffre clé » du lendemain 07h45 — SUPPRIMÉ le 9 déc 2026 (décision de l'utilisateur)
Remplacé par « La une du jour » à 09h00 (campus-bourse/une/PROCEDURE.md, autre tâche). Ne programme plus rien à 07h45.
