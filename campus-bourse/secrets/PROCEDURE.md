> **VIDÉO COMMENTÉE (01/01/2027, PRIORITAIRE sur les consignes de rendu vidéo de ce fichier)** : le Reel du Secret (TikTok 12h, Facebook 13h) se rend avec
> outils/reel_voix.py, pas reel_secret.py. Écris secrets/<NNN>/voix.json : choc (l'accroche, icône), puis pour chaque étape une scène « barres »,
> « compteur » ou « icones » avec les MÊMES chiffres que secret.json, une scène « texte » (surtitre « À RETENIR »), une scène « geste » (surtitre
> « VÉRIFIE-LE TOI-MÊME ») ; « dit » court, oral, tutoiement ; « controle » pour chaque calcul ; pas de scène fin (imposée). Modèle : fiches/SCRC/voix.json.
> Le PDF LinkedIn reste fait avec reel_secret.py. Vidéo : reel_voix.mp4 (35-55 s). Kit YouTube : campus-bourse/youtube/PROCEDURE.md.

> **KIT YOUTUBE (01/01/2027, prioritaire)** : après la programmation, prépare et envoie le kit YouTube Shorts de la vidéo selon campus-bourse/youtube/PROCEDURE.md (publication manuelle par l'utilisateur).

> **30/12/2026 — CTA : modèle unique « 👉 Crée ton compte gratuit et … » (TON.md, section CTA UNIQUE), prioritaire sur tout CTA ci-dessous.**

> ⚠️ 24/12/2026 : SOURCES CITÉES dans les posts (campus-bourse/REGLES_24DEC.md §1), même si ce fichier ou le texte de la tâche dit « aucune source ». Décisions de sociétés : seulement dans le cadre §2.

> ⚠️ AVANT D'ÉCRIRE : lire campus-bourse/TON.md (7 leviers : surprise, émotion, curiosité, confiance, autorité, preuves, facilité) et passer l'accroche dans `python3 -I outils/anti_repetition.py "<accroche + idée>"` — REPETITION = changer d'angle. Bloquant (22/12/2026).

# LE SECRET DU JOUR — validé par l'utilisateur le 18/12/2026

Un mécanisme de la bourse expliqué avec un VRAI titre de la BRVM et des chiffres vérifiés. But : éveiller, surprendre, faire comprendre les titres.
Jours ouvrables (lundi à vendredi). Une même vidéo / un même document par jour :
| Canal | Heure (Dakar) | Forme |
|---|---|---|
| TikTok | 12h00 | Reel (remplace le format signature sur TikTok du lundi au vendredi) |
| LinkedIn | 12h30 | Document PDF (seul post LinkedIn du jour) |
| Facebook | 13h00 | Reel (remplace le Flash infos, arrêté) |

## Structure (méthode « 1 concept = 1 document », validée le 18/12/2026)
accroche (question qui pique + vrai chiffre BRVM) → 1 à 3 étapes (un seul chiffre en gros par carte) → LE SECRET → LA MÉTHODE CAMPUS BOURSE
(champ "methode" : 2-3 phrases, comment vérifier soi-même ce mécanisme avec les fonctionnalités RÉELLES de programme.md, jamais de verdict) →
À RETENIR + question + « Commente le nom d'une société » → fin (champ "cta_fin" : 2 lignes, tension puis solution).
Zéro vente forcée : 90 % de méthode gratuite, une phrase sobre vers le site à la fin.

## CTA en 2 lignes (tension, puis le GESTE DU JOUR lié au sujet, puis le lien)
« 5 exercices » / « 5 derniers exercices » : formule usée (22/12/2026), plus dans les CTA ; seulement si c'est le sujet même du post, 1 fois par semaine au plus, noter [5ex] dans journal.csv.
 — versions CONFORMES, à varier
Facebook (tutoiement) :
1. Défi de vérification : « 👉 Et l'action que tu détiens, passe-t-elle ce test ? Ne devine plus : fais le calcul sur campusbourse.com (essai gratuit 7 jours). »
2. Effet miroir : « 👉 En bourse, ce qu'on ignore coûte souvent plus cher que ce qu'on paie. Avant ton prochain ordre, lis les chiffres de la société sur campusbourse.com (7 jours gratuits). »
3. Lien titre : « 👉 Le bénéfice de <Société> depuis 2021 ne raconte pas la même histoire que son cours du jour. Regarde-le sur https://campusbourse.com/titres/<slug> (essai gratuit 7 jours). »
4. Commentaire : « 👉 Commente le nom d'une société de la BRVM : la plus demandée sera dans un prochain secret, avec ses vrais chiffres. Ses chiffres sont déjà sur campusbourse.com (essai gratuit 7 jours). »
LinkedIn : mêmes idées en vouvoiement. TikTok : « Commente le nom d'une société 👇 » dans l'accroche.
INTERDIT dans tout CTA : « vraie note », « score », « vraie valeur », « je te dis si elle est solide », « NE PAS ACHETER », « zone d'achat (sécurisé) »,
nombre de titres par statut de la plateforme, durée chiffrée non vérifiée (« en 10 secondes »). Les sociétés commentées deviennent des secrets FACTUELS, jamais un avis.

## Étapes de la tâche
1. Prendre la 1re ligne « a_faire » de ordre.csv. Si aucune : CRÉER un nouveau secret (voir « Créer un secret »).
2. `python3 -I outils/reel_secret.py campus-bourse/secrets/<dossier>/secret.json --reel <dossier>/reel.mp4 --pdf <dossier>/document.pdf --images /tmp/sec`
   (verifier() refuse les mots interdits). Regarder avec Read /tmp/sec_0..5.jpg et /tmp/sec_p1..6.jpg : rien ne déborde, chiffres justes.
3. Buffer (organisation 6638d32f44a7f39c6aca3fc7) : upload_asset avec `file` {name,size} puis PUT du fichier (curl --data-binary).
   - TikTok 6b022cf8ece6dfde5f4d8545, 12:00 : assets [{video:{id}}] ; texte = 1 phrase d'accroche + « Pas un conseil en investissement. » +
     hashtags, DONT OBLIGATOIREMENT #SecretDeLaBourse (le garde-fou garde le post de 12h qui le porte) : #SecretDeLaBourse #BRVM #Bourse #InvestirEnAfrique #CampusBourse #FinanceTikTok
   - LinkedIn 6b022cbaece6dfde5f4d7f8b, 12:30 : assets [{document:{id, title:"Le secret de la bourse n° N : <titre>"}}] ; texte en VOUVOIEMENT,
     6 à 9 courts paragraphes : le fait, la question, l'explication, le réflexe à retenir, la question en commentaire, mention finale + 4 hashtags.
     JUSTE AVANT la mention finale, la ligne CTA (22/12/2026) : un CTA en 2 lignes lié au GESTE du jour (ex. « Faites ce calcul sur les sociétés que vous suivez : https://campusbourse.com, essai gratuit de 7 jours, sans carte bancaire. »), différent de celui de la veille
   - Facebook 6b0708a98541f09ecb9f4370, 13:00 : metadata {facebook:{type:"reel"}}, assets [{video:{id}}] ; texte en TUTOIEMENT : 🔑 accroche,
     « Personne. / La réponse », calcul en 2-3 lignes, « Le secret : … », question + « Réponds en commentaire 👇 », lien vers la fiche
     (https://campusbourse.com/titres/<slug> si une société est citée, sinon https://campusbourse.com/inscription) + « essai gratuit 7 jours, sans carte bancaire »,
     « Le secret de la bourse n° N. Un nouveau chaque jour à 13h. », mention finale.
   Mention finale : « Campus Bourse | La référence de l'analyse fondamentale à la BRVM » puis « Pas un conseil en investissement. ».
4. VÉRIFIER : list_posts scheduled → les 3 posts existent à la bonne heure. Si l'un manque, le recréer une fois ; sinon le noter dans rapports/problemes.md.
5. ordre.csv : passer la ligne à « publie AAAA-MM-JJ » avec les ids des posts. Sources dans le champ « sources » du JSON et dans journal.csv. Commit + push
   (git checkout -- outils/__pycache__ avant ; ne jamais committer __pycache__).

## Règles de contenu (en plus des contraintes permanentes)
- Chaque chiffre vient d'un BOC (brvm.org, boc_AAAAMMJJ_2.pdf), du classeur v8 (1QjS_sotkJCKsdwQwPIxeZ5Jg9qqexiTc_40vxIVk4K8), d'un bilan
  campus-bourse/bilan/<séance>/donnees.json, ou d'un calcul simple sur ces données. Recalculer chaque chiffre avant le rendu.
- Jamais : statut, score, verdict, prix sécurisé, valeur intrinsèque, projection, prévision, performance de la méthode, performance d'indice depuis le 1er janvier.
- Nommer une société est permis pour illustrer un MÉCANISME, jamais pour la juger. Pas de source citée dans les textes publiés.
- Une société en difficulté se traite avec des faits, sans moquerie. Ton : phrases courtes, surprise, curiosité.

## Créer un secret (quand ordre.csv est vide)
Idées à vérifier sur les données avant usage (n'en garder que si les chiffres sont trouvés) :
- Le détachement du dividende : le cours de la veille et du jour de détachement dans les BOC.
- La capitalisation : cours × nombre d'actions (classeur 'Données historiques' col. K) ; une action chère n'est pas forcément une grosse société.
- Le ROE : deux sociétés au bénéfice proche, capitaux propres très différents (classeur).
- Le PER trompeur : un résultat qui s'effondre ou explose une année fait bouger le PER sans que le cours bouge (classeur).
- Les titres sans échange : nombre de titres à 0 F échangé sur une séance (bilan donnees.json).
- Le bénéfice qui monte quand le cours baisse, ou l'inverse, sur 5 exercices (classeur + BOC).
- Le dividende qui disparaît une année (classeur, dividende 0).
Numéroter à la suite, créer <NNN-mot>/secret.json, ajouter la ligne à ordre.csv.
