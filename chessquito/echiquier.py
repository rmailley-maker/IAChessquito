'''
Module contenant des classes pour représenter un échiquier, manipuler ses
pièces et déterminer les coups possibles.
'''

import dataclasses
import functools
import itertools
import copy

from collections.abc import Iterator
from .config import DIMENSIONS_PLATEAU
from .piece import Couleur, Piece, Type
from .position import Colonne, Coordonnees, Position, Traverse
from .utils import position_vers_coordonnees

class CaseDejaOccupee(Exception):
    """
    Exception lancée lors d'une tentative de placement d'une pièce sur
    une case déjà occupée de l'échiquier (lors d'une initialisation de partie).
    """

class CoupInvalide(Exception):
    """
    Classe mère des exceptions pour les coups invalides.
    Généralement utilisée à travers une levée d'exception d'une de ses classes
    filles que son CoupAPartirDeCaseVide et CoupIllegal.
    """

class CoupAPartirDeCaseVide(CoupInvalide):
    """
    Exception lancée lors d'une tentative détermination de coup à partir d'une
    case vide.
    """

class CoupIllegal(CoupInvalide):
    """
    Exception lancée lors d'une tentative de déplacement d'une pièce sur
    une case ne faisant pas partie de son ensemble de cases destination
    authorisées (le déplacement viole les règles de jeu).
    """

# Une case de l'échiquier comporte une pièce ou est vide (None).
Case = Piece | None

# Le plateau de jeu de l'échiquier est une liste 2D de Cases.
# Le premier indice i de la liste correspond à la (4-i)-ième traverse
# du plateau (voir la correspondance inversée dans l'Enum Traverse) et
# le deuxième indice j de la liste correspond à la j-ième colonne du plateau
# (voir la correspondance dans l'Enum Colonne), dans le sens alphabétique.
Plateau = list[list[Case]]

@dataclasses.dataclass(frozen=True)
class Echiquier:
    """Classe représentant un échiquier et calculant les coups possibles.

    Cette classe permet l'accès aux pièces du jeu en utilisant un indexage avec
    une `Position` mais on lui préfèrera l'usage de méthodes comme `placer` ou
    `deplacer` qui lancent des exceptions en cas de modifications de
    l'échiquier qui violent les règles du jeu.
    """
    plateau: Plateau

    @classmethod
    def creer_vierge(cls) -> "Echiquier":
        """Crée un nouvel échiquier ne contenant aucune pièce."""
        plateau: Plateau = []
        for i in range(DIMENSIONS_PLATEAU):
            plateau.append([None] * DIMENSIONS_PLATEAU)
        return Echiquier(plateau)

    def __getitem__(self, position: Position) -> Case:
        coordonnees = position_vers_coordonnees(position)
        return self.plateau[coordonnees.traverse][coordonnees.colonne]

    def __eq__(self, o):
        if not isinstance(o, Echiquier):
            return NotImplemented
        return self.plateau == o.plateau

    def __hash__(self):
        return hash(tuple([v for traverse in self.plateau for v in traverse]))

    def afficher(self) -> None:
        """Affiche l'échiquier sur la sortie standard."""
        for y, ligne in enumerate(self.plateau):
            print(f"{DIMENSIONS_PLATEAU - y}|", end="")
            for case in ligne:
                if case is None:
                    print(f"  . ", end="")
                else:
                    print(f" {case}", end="")
            print()
        print("  ----------------")
        print("    ", end="")
        for c in Colonne:
            print(f"{c.name}   ", end="")
        print()

    def placer(self, piece: Piece, position: Position) -> 'Echiquier':
        """Place une nouvelle pièce sur l'échiquier à la position indiquée.

        Si l'échiquier possède déjà une pièce à la position donnée, cette
        méthode lance une exception `CaseDejaOccupee`.
        """
        if self[position] is not None:
            raise CaseDejaOccupee(f"{position}: {self[position]}")
        coordonnees = position_vers_coordonnees(position)
        nPlateau = copy.deepcopy(self.plateau)
        nPlateau[coordonnees.traverse][coordonnees.colonne] = piece
        return Echiquier(nPlateau)

    def deplacer(
            self,
            position_initiale: Position,
            position_finale :Position,
            tenir_compte_menace: bool = True) -> tuple['Echiquier', bool]:
        """Déplace une pièce sur l'échiquier d'une position à l'autre.

        Elle retourne vrai si le déplacement a été effectué sans prise,
        faux sinon.

        Cette méthode peut échouer en lançant une exception `CoupInvalide`.

        Si aucune pièce ne se trouve sur la position initiale, cette méthode
        lance une exception `CoupAPartirDeCaseVide`.

        Si le déplacement final ne constitue pas un coup jouable par la pièce
        se trouvant sur la position initiale, cette méthode lance une exception
        `CoupIllegal`. On notera que le booléen tenir_compte_menace altère
        la liste des coups considérés légaux. Par défaut à True, la fonction
        deplacer considère comme illégaux les déplacements sur des cases
        menaçant le roi. Si le booléen est mis à faux, la fonction authorise
        les déplacements qui mettent en échec le roi.
        """
        deplacement_sans_prise = False
        piece: Case = self[position_initiale]
        if piece is None:
            raise CoupAPartirDeCaseVide(str(position_initiale))
        coups_possibles = self.generer_coups_possibles(
                position_initiale,
                tenir_compte_menace)
        position_initiale = position_vers_coordonnees(position_initiale)
        position_finale = position_vers_coordonnees(position_finale)
        if position_finale not in coups_possibles:
            raise CoupIllegal(
                    f"{position_finale} n'appartient pas à: {coups_possibles}")
        if self[position_finale] is None :
            deplacement_sans_prise = True
        nPlateau = copy.deepcopy(self.plateau)
        nPlateau[position_finale.traverse][position_finale.colonne] = piece
        nPlateau[position_initiale.traverse][position_initiale.colonne] =  None
        return Echiquier(nPlateau), deplacement_sans_prise

    @staticmethod
    def indice_est_dans_echiquier(i: int) -> bool:
        """
        Retourne vrai si i est un indice utilisable comme composante d'une
        `Position`, faux sinon.
        """
        return 0 <= i < DIMENSIONS_PLATEAU

    def position_est_dans_echiquier(self, position: Position) -> bool:
        """
        Retourne vrai si la position donnée appartient à l'échiquier,
        faux sinon.
        """
        # Note 1: ici on peut appliquer map sur position qui peut être un tuple
        #         ou une Coordonnees car les deux sont itérables: en effet,
        #         Coordonnees implante __getitem__ donc est itérable pour des
        #         raisons historiques (__getitem__ prédate __iter__).
        # Note 2: on préfèrera de toute façon utiliser un tuple ici plutôt
        #         qu'une Coordonnees puisque ces dernières sont sécurisées et
        #         ne permettent pas de sortir de l'échiquier puisque les
        #         composantes sont implantées sous forme d'énumérations,
        #         rendant l'appel à cette fonction inutile.
        # Note 3: on retrouve ici un problème classique de non-composabilité
        #         entre exceptions et fonctions de filtrage fonctionnelles.
        return all(map(self.indice_est_dans_echiquier, iter(position)))

    def positions_sont_alliees(
            self,
            position1: Position,
            position2: Position) -> bool:
        """
        Retourne vrai si les deux pièces aux positions indiquéés sont de même
        couleur, faux sinon.
        """
        if not self.position_est_dans_echiquier(position1) or \
                not self.position_est_dans_echiquier(position2):
            return False
        piece1: Case = self[position1]
        piece2: Case = self[position2]
        if piece1 is None or piece2 is None:
            return False
        return piece1.couleur is piece2.couleur

    def positions_sont_ennemies(
            self, position1: Position,
            position2: Position) -> bool:
        """
        Retourne vrai si les deux pièces aux positions indiquéés sont de
        couleurs différentes, faux sinon.
        """
        if not self.position_est_dans_echiquier(position1) or \
                not self.position_est_dans_echiquier(position2):
            return False
        piece1: Case = self[position1]
        piece2: Case = self[position2]
        if piece1 is None or piece2 is None:
            return False
        return piece1.couleur is not piece2.couleur

    def generer_coups_possibles(
            self,
            position: Position,
            tenir_compte_menace: bool = True,
            ) -> Iterator[Coordonnees]:
        """
        Retourne un itérateur contenant tous les coups possibles pour une
        pièce se trouvant à la position indiquée.
        Par défaut, tenir_compte_menace est True et la fonction génère
        seulement des coups qui ne metteront pas le roi en échec. Si ce
        booléen est mis à False, la fonction ne réalise pas cette vérification.

        Si aucune pièce ne se trouve sur la position initiale, cette méthode
        lance une exception `CoupAPartirDeCaseVide`.
        """
        piece: Case = self[position]
        if piece is None:
            raise CoupAPartirDeCaseVide(str(position))
        x_i, y_i = dataclasses.astuple(position_vers_coordonnees(position))

        def generer_coups_axiaux(
                delta_y: int,
                delta_x: int) -> Iterator[Position]:
            """
            Génère les coups en avançant par ajout de delta_y et delta_x
            successifs sur les composantes de la position de départ, formant
            un déplacement selon un axe. La génération s'arrête lors de la
            sortie de l'échiquier, de la rencontre d'une pièce amie ou de la
            rencontre d'une pièce ennemie.
            """
            for i in range(1, DIMENSIONS_PLATEAU):
                coup: Position = (y_i + (i * delta_y), x_i + (i * delta_x))
                if not self.position_est_dans_echiquier(coup):
                    return
                piece_du_coup: Case = self[coup]
                if piece_du_coup is not None:
                    if piece_du_coup.couleur != piece.couleur:
                        yield coup
                    return
                yield coup

        def generer_coups_pion() -> Iterator[Position]:
            coups_verticaux = filter(
                    lambda position: self[position] is None,
                    filter(
                        self.position_est_dans_echiquier,
                        ((y_i + delta, x_i) for delta in (-1, +1))))
            coups_prises = filter(
                    functools.partial(self.positions_sont_ennemies, position),
                    filter(
                        self.position_est_dans_echiquier,
                        ((y_i + delta_y, x_i + delta_x)
                         for delta_y in (-1, +1)
                         for delta_x in (-1, +1))))
            return itertools.chain(coups_verticaux, coups_prises)

        def generer_coups_cavalier() -> Iterator[Position]:
            return itertools.filterfalse(
                    functools.partial(self.positions_sont_alliees, position),
                    filter(
                        self.position_est_dans_echiquier,
                        ((y_i + (s1 * y), x_i + (s2 * x))
                        for x in range(1, 3)
                        for y in range(1, 3)
                        for s1 in (+1, -1)
                        for s2 in (+1, -1)
                        if x != y)))

        def generer_coups_fou() -> Iterator[Position]:
            return itertools.chain.from_iterable(
                    (generer_coups_axiaux(delta_y, delta_x)
                     for delta_y in (+1, -1)
                     for delta_x in (+1, -1)))

        def generer_coups_tour() -> Iterator[Position]:
            return itertools.chain(
                    itertools.chain.from_iterable(
                        (
                            generer_coups_axiaux(delta, 0)
                            for delta in (+1, -1))
                        ),
                    itertools.chain.from_iterable(
                        (
                            generer_coups_axiaux(0, delta)
                            for delta in (+1, -1))
                        ))

        def generer_coups_roi(tenir_compte_menace: bool = True) \
                -> Iterator[Position]:
            """Fonction utilitaire de genération des coups du roi.

            Par défaut, la fonction génère les coups du roi en prenant en
            compte de ne pas générer des coups qui mettent le roi en échec.
            Si le booléen tenir_compte_menace est mis à False, elle ignore
            cette restriction.

            Vous trouvez que le code pue la pisse ? C'est normal, c'est le cas:
            il n'y a pas de manière simple et efficace de filtrer les coups
            qui placent le roi dans une position menacée.

            Pour générer les positions sans mise en échec, il faut générer tous
            les coups théoriques sans restriction sur ce cas précis et ensuite
            générer un nouvel échiquier plaçant le roi en chacun de ces coups.
            Tous les coups asssociés à des échiquiers où le roi est menacé sur
            sa nouvelle position doivent par la suite être supprimé des coups
            générés.
            """
            coups_theoriques = itertools.filterfalse(
                    functools.partial(self.positions_sont_alliees, position),
                    filter(
                        self.position_est_dans_echiquier,
                        ((y_i + y, x_i + x)
                        for x in (-1, 0, +1)
                        for y in (-1, 0, +1)
                        if (x, y) != (0, 0))))
            if not tenir_compte_menace:
                yield from coups_theoriques
                return
            if piece.couleur is Couleur.NOIR:
                couleur_adverse = Couleur.BLANC
            else:
                couleur_adverse = Couleur.NOIR
            for coup in coups_theoriques:
                echiquierApresCoup, _ = self.deplacer(
                        position,
                        coup,
                        tenir_compte_menace=False)
                if not echiquierApresCoup.calcule_niveau_menace(
                        coup, couleur_adverse):
                    yield coup


        return map(lambda item: Coordonnees(Colonne(item[1]),
                                            Traverse(item[0])),
                   {
                       Type.PION: generer_coups_pion(),
                       Type.CAVALIER: generer_coups_cavalier(),
                       Type.FOU: generer_coups_fou(),
                       Type.TOUR: generer_coups_tour(),
                       Type.DAME: itertools.chain(
                           generer_coups_fou(),
                           generer_coups_tour()),
                       Type.ROI: generer_coups_roi(tenir_compte_menace)
                   }[piece.type])

    def calcule_niveau_menace(
            self,
            position : Position,
            couleur_menacante: Couleur) -> int:
        """Retourne le nombre de pièces d'une couleur menacant une position."""
        niveau_menace = 0
        for i in range(DIMENSIONS_PLATEAU):
            for j in range(DIMENSIONS_PLATEAU):
                piece = self[(i,j)]
                if piece is None or piece.couleur is not couleur_menacante:
                    continue
                for positionPossible in self.generer_coups_possibles(
                        (i,j),
                        tenir_compte_menace=False) :
                    # Un pion menace en diagonale, pas verticalement.
                    if (piece.type is Type.PION and
                        position[0] in (i+1, i-1) and
                        position[1] == j):
                        continue
                    if positionPossible == position :
                        niveau_menace += 1
        return niveau_menace

    def roi_en_echec(self, couleur: Couleur) -> bool:
        """Retourne si oui on non le roi d'une couleur donnée est en échec."""
        coordonnees_menacees: set[Coordonnees] = set()
        coordonnees_roi: Coordonnees | None = None
        if couleur is Couleur.NOIR:
            couleur_adverse = Couleur.BLANC
        else:
            couleur_adverse = Couleur.NOIR
        for i in range(DIMENSIONS_PLATEAU):
            for j in range(DIMENSIONS_PLATEAU):
                piece = self[(i,j)]
                if piece is None:
                    continue
                if piece.couleur is couleur:
                    if piece.type is Type.ROI:
                        coordonnees_roi = position_vers_coordonnees((i, j))
                    continue
                for coup in self.generer_coups_possibles((i, j)):
                    if self.calcule_niveau_menace(coup, couleur_adverse):
                        coordonnees_menacees.add(coup)
        if coordonnees_roi is None:
            raise RuntimeError("Roi absent de l'échiquier.")
        return coordonnees_roi in coordonnees_menacees
