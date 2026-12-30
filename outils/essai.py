"""Durée de l'essai gratuit, réglable dans /admin du site (décision de l'utilisateur du 24/12/2026 : 0 à 30 jours, 7 par défaut).
Source unique pour tous les visuels et textes : campus-bourse/ESSAI_JOURS.txt (un entier). Ne jamais écrire « 7 jours » en dur.
  jours()        -> int
  cta()          -> « Essai gratuit 7 jours » / « Essai gratuit 1 jour » / « Créer mon accès gratuit » (si 0)
  phrase()       -> « essai gratuit de 7 jours » / « essai gratuit d'1 jour » / « accès gratuit »
"""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "campus-bourse", "ESSAI_JOURS.txt")
def jours():
    try: n = int(open(F).read().strip())
    except Exception: n = 7
    return n if 0 <= n <= 30 else 7
def duree(n=None):
    n = jours() if n is None else n
    return "1 jour" if n == 1 else f"{n} jours"
def cta():
    """Bouton de fin des visuels (court). Décision du 30/12/2026 : « Crée ton compte gratuit »."""
    return "Crée ton compte gratuit"
def phrase():
    n = jours(); return "accès gratuit" if n == 0 else ("essai gratuit d'1 jour" if n == 1 else f"essai gratuit de {n} jours")
if __name__ == "__main__":
    print(jours(), "|", cta(), "|", phrase())
