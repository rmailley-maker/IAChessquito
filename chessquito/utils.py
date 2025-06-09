'''
Module de fonctions et classes utilitaires.
'''


from collections.abc import Iterator
from .position import Colonne, Coordonnees, Position, Traverse

def position_vers_coordonnees(position: Position) -> Coordonnees:
    """Fonction de conversion d'une Position en une Coordonnees."""
    if isinstance(position, Coordonnees):
        return position
    # On est en présence d'un tuple (Traverse, Colonne).
    return Coordonnees(Colonne(position[1]), Traverse(position[0]))

def printi(iterator: Iterator) -> None:
    """Fonction permettant l'affichage d'un iterateur sous forme de liste."""
    print(list(iterator))
