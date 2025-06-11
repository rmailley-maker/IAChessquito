'''
Module contenant le code pour les différents modes de représentation d'une
position dans le jeu (typiquement, une Coordonnee ou un tuple (int, int)).
'''

import dataclasses
import enum

from .config import DIMENSIONS_PLATEAU

class Colonne(enum.IntEnum):
    """
    Représente une colonne de l'échiquier dans sa représentation algébrique.
    """
    A = 0
    B = 1
    C = 2
    D = 3

    @classmethod
    def creer_par_lettre(cls, lettre: str) -> 'Colonne':
        """Crée une Colonne en utilisant sa composante algébrique."""
        return Colonne('abcd'.find(lettre.lower()))

    def __repr__(self):
        return 'abcd'[self.value]

class Traverse(enum.IntEnum):
    """
    Représente une traverse de l'échiquier dans sa représentation algébrique.

    On remarquera que comme sémantiquement les indices commencent à 1, il y a
    de-facto un décalage avec l'indiçage d'une liste commençant à zéro.

    Ainsi, il a été décidé d'inverser l'indiçage par rapport à l'implantation
    de Plateau pour que le Plateau représente l'état du jeu avec l'origine
    (0, 0) située en haut à gauche.
    La sémantique inversée de Traverse permet d'inverser le sens des traverses
    et de traiter les Coordonnees comme si l'origine (0, 0), (en fait a1),
    se situait en bas à gauche, comme sur un vrai plateau de jeu d'échecs.
    """
    UN = 3
    DEUX = 2
    TROIS = 1
    QUATRE = 0

    @classmethod
    def creer_par_nombre(cls, nombre: int) -> 'Traverse':
        """Crée une Traverse en utilisant sa composante algébrique."""
        return Traverse(DIMENSIONS_PLATEAU - int(nombre))

    def __repr__(self):
        return '4321'[self.value]

@dataclasses.dataclass(frozen=True)
class Coordonnees:
    """Représente une position d'échiquier par le couple (Colonne, Traverse).

    Cette classe représente des coordonnées sur un plateau de jeu d'échecs en
    utilisant la notation algébrique (a1, f3, etc) mais permet aussi l'accès
    à ses composantes par un indexage similaire à celui d'un tuple
    (Traverse, Colonne), ce qui correspond à l'implantation de l'indexage de
    Plateau sous forme de liste 2D.
    """
    colonne: Colonne
    traverse: Traverse

    @classmethod
    def creer_par_notation(cls, notation_algebrique: str) -> 'Coordonnees':
        """Crée une Coordonnees en utilisant sa notation algébrique."""
        return Coordonnees(
                Colonne.creer_par_lettre(notation_algebrique[0]),
                Traverse.creer_par_nombre(int(notation_algebrique[1])))

    def __getitem__(self, i: int) -> Colonne | Traverse:
        """Extrait une composante par indiçage sur (Traverse, Colonne)."""
        match i:
            case 0:
                return self.traverse
            case 1:
                return self.colonne
            case _:
                raise IndexError('Coordonnees ne peut être indexée que par 0 '
                                 'ou 1 en tant que tuple (Traverse, Colonne).')

    def __eq__(self, autre) -> bool:
        if not isinstance(self, Position):
            return NotImplemented
        return (self[0], self[1]) == (autre[0], autre[1])

    def __repr__(self):
        return f"{self.colonne!r}{self.traverse!r}"

Position = Coordonnees | tuple[int, int]
