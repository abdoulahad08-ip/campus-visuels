# Objectifs Campus Bourse

## TROIS NIVEAUX (arbitrage du 24/12/2026, PRIORITAIRE) : à J90 (10 mars 2027) minimum 500 inscrits / 50 Premium ; cible 1 500 / 150 ;
ambition officielle 5 000 / 500. Pilotage hebdomadaire par étapes ; mesurer en priorité le coût d'acquisition, le taux d'activation et la conversion essai → Premium.
Point de départ au 24/12/2026 : 4 comptes utilisateurs (+1 administrateur), 0 abonné payant.

## OBJECTIFS À 90 JOURS (fixés le 10 déc 2026 par l'utilisateur — PRIORITAIRES ; objectifs de pilotage, pas des prévisions)
| Échéance | Inscrits cumulés | Abonnés Premium | Conversion inscription → Premium |
| J30 = 9 janv. 2027 | 1 000 | 50 | 5 % |
| J60 = 8 févr. 2027 | 3 000 | 200 | 7 % |
| J90 = 10 mars 2027 | 5 000 | 500 | 10 % |
Point de départ mesuré dans la base du site le 10 déc 2026 : 3 comptes au total (premier le 15 nov., dernier le 20 nov.), 3 essais
démarrés, 0 abonné Premium payant, 0 utilisateur actif sur 7 jours, ~750 visiteurs sur 30 jours → taux d'inscription ≈ 0,4 %.
PRIORITÉ N°1 : vérifier et fluidifier le parcours inscription → essai → paiement (aucune inscription depuis le 20 nov.).
Indicateurs du dimanche : portée, vues vidéo, visites du site, inscriptions, utilisateurs actifs, essais, abonnements, renouvellements.
Mesure de l'entonnoir : base du site (Lovable query_database, projet 936706b1-e714-4d18-852e-27d4ea276346, LECTURE SEULE, chiffres
agrégés uniquement, jamais d'e-mail ni de nom) : auth.users (inscrits), activity_events (actifs), subscriptions (essais : trial_started_at ;
Premium : paid_started_at et current_period_end > now()), purchases (paiements), site_visits (visiteurs).

## Horizon décembre 2027 (fixé le 9 déc 2026)
Référence : projection de l'utilisateur, scénario RÉALISTE (198 abonnés payants à M12, 1 800 inscrits, conversion 11 %, churn ≤ 4 %/mois).
Paliers : P1 = 50–100 payants (MRR > 600 000 FCFA) · P2 = 180–250 payants, rétention 3 mois > 85 % · P3 = 500+ payants + partenariats SGI / clubs.

## Point de départ mesuré (9 déc 2026, 30 derniers jours)
- Site : 747 visiteurs, 2 308 pages vues, 3,1 pages/visite, rebond 34 % ; 440 visiteurs du Sénégal, 5 de Côte d'Ivoire.
  Trafic en baisse : ~60/jour fin novembre → ~10/jour début décembre.
- Sources : Direct 537, Google (connexion) 141, Facebook 24 seulement, recherche Google 16.
- Réseaux (Buffer) : 192 posts → 12 997 personnes atteintes, 302 réactions, 20 commentaires, 2 partages (engagement 2,37 %).
- Ventes Premium : non lues (connecteur Chariow déconnecté le 9 déc).
DIAGNOSTIC : le goulot n'est pas le nombre de posts, c'est le passage réseaux → site (≈ 24 visites venues de Facebook pour 192 posts)
et la conversion site → paiement (non mesurée).

## Jalons mensuels (scénario réaliste, prix officiels actuels 4 900 FCFA/mois – 49 000 FCFA/an)
| Fin de mois | Inscrits cumulés | Payants actifs | Visiteurs/mois | Visites venues des réseaux/mois |
| janv. 2027 | 150 | 15 | 1 500 | 300 |
| mars 2027 | 450 | 50 (P1) | 3 000 | 800 |
| juin 2027 | 1 000 | 110 | 5 000 | 1 500 |
| sept. 2027 | 1 400 | 160 | 6 000 | 1 800 |
| déc. 2027 | 1 800 | 198 | 7 000 | 2 000 |
NB : à 4 900 FCFA/mois, 198 payants ≈ 970 000 FCFA de MRR (la projection de 2,7 M suppose 10 000 / 25 000 FCFA) : décision de prix = utilisateur.

## Leviers (par ordre d'impact)
1. Faire CLIQUER : chaque post renvoie vers UNE action précise sur le site (« ouvre la fiche Sonatel », « compare 2 banques »), pas vers
   la page d'accueil en général. Les posts qui génèrent des clics sont doublés, les autres coupés (rapport hebdo).
2. Faire PARTAGER : contenus rares et utiles (La une, anti-pièges, fiches) + appel au partage / à l'enregistrement (règles VIRALITÉ).
3. Convertir à la main ce qui chauffe : commentaires et messages → WhatsApp → relances J+2 / J+6 / fin d'essai (vente-whatsapp.md).
4. Saisonnalité : publication des comptes et saison des dividendes (mars–juin) = pic de recherche → fiches et anti-pièges en priorité.
5. Partenariats SGI / clubs d'investissement (packs de licences) : dossier à préparer, décision et démarche = utilisateur.
