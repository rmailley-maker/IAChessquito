'''
Module contenant le code pour représenter les pièces du jeu.
'''

import enum
import dataclasses
import typing

from . import config

class Type(enum.IntEnum):
    """Type d'une pièce d'échecs."""
    PION = 1
    CAVALIER = 2
    FOU = 3
    TOUR = 4
    DAME = 5
    ROI = 6

class Couleur(enum.IntEnum):
    """Couleur d'une pièce d'échecs."""
    NOIR = 1
    BLANC = 2

@dataclasses.dataclass(frozen=True)
class Piece:
    """Pièce du jeu d'échecs, avec joli affichage (optionnel)."""
    type: Type
    couleur: Couleur

    UTILISER_SYMBOLES_DE_PIECES_UNICODE: typing.ClassVar[bool] = \
            config.UTILISER_SYMBOLES_DE_PIECES_UNICODE

    @classmethod
    def definir_utiliser_symboles_de_pieces_unicode(cls, valeur: bool) -> None:
        """Changement de l'affichage des pièces (latin ou unicode)."""
        Piece.UTILISER_SYMBOLES_DE_PIECES_UNICODE = valeur

    def __repr__(self) -> str:
        if Piece.UTILISER_SYMBOLES_DE_PIECES_UNICODE:
            return {
                Type.PION: { Couleur.NOIR: ' ♟ ', Couleur.BLANC: ' ♙ ' },
                Type.CAVALIER: { Couleur.NOIR: ' ♞ ', Couleur.BLANC: ' ♘ ' },
                Type.FOU: { Couleur.NOIR: ' ♝ ', Couleur.BLANC: ' ♗ ' },
                Type.TOUR: { Couleur.NOIR: ' ♜ ', Couleur.BLANC: ' ♖ ' },
                Type.DAME: { Couleur.NOIR: ' ♛ ', Couleur.BLANC: ' ♕ ' },
                Type.ROI: { Couleur.NOIR: ' ♚ ', Couleur.BLANC: ' ♔ ' },
            }[self.type][self.couleur]
        else:
            return {
                Type.PION: { Couleur.NOIR: ' Pn', Couleur.BLANC: ' Pb' },
                Type.CAVALIER: { Couleur.NOIR: ' Cn', Couleur.BLANC: ' Cb' },
                Type.FOU: { Couleur.NOIR: ' Fn', Couleur.BLANC: ' Fb' },
                Type.TOUR: { Couleur.NOIR: ' Tn', Couleur.BLANC: ' Tb' },
                Type.DAME: { Couleur.NOIR: ' Dn', Couleur.BLANC: ' Db' },
                Type.ROI: { Couleur.NOIR: ' Rn', Couleur.BLANC: ' Rb' }
            }[self.type][self.couleur]
