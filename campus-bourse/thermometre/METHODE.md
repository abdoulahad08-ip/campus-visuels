# Le Thermomètre BRVM — méthode (prototype du 10 déc 2026, à valider par l'utilisateur)
Indice propriétaire Campus Bourse, de 0 à 100, qui mesure L'AMPLEUR du mouvement de la cote (large ou porté par quelques titres).
Ce n'est ni une prévision, ni un signal d'achat ou de vente.
Données : cours de clôture officiels (brvm.org, recoupés avec le classeur v8), fenêtre = 20 derniers cours de chaque société.
Composantes (chacune de 0 à 100), score = leur moyenne :
1. Au-dessus de la moyenne du mois : 100 × (titres dont le cours > moyenne des 20 cours) / titres suivis.
2. Largeur de la séance : 100 × hausses / (hausses + baisses).
3. Position dans la fourchette du mois : moyenne, sur tous les titres, de (cours − plus bas) / (plus haut − plus bas) × 100.
4. Plus hauts / plus bas : 50 + 50 × (titres à leur plus haut du mois − titres à leur plus bas du mois) / titres suivis.
Zones : 0–35 FROID · 35–65 TIÈDE · 65–100 CHAUD. Volatilité affichée à part (moyenne des variations quotidiennes absolues).
Première valeur : séance du 9 déc 2026 = 51/100 (tiède) ; 22/46 titres au-dessus de leur moyenne, 17 hausses / 13 baisses,
position 49, 2 plus hauts / 2 plus bas, volatilité 2,1 % par séance. Outil : outils/thermometre.py.
