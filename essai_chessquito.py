import argparse
import dataclasses
import enum
import functools
import itertools
import math
import typing
import sys


## config.py
#'''
#Module contenant des variables globales de configuration du projet.
#'''

# Si vrai(par défaut), utilisation de la plage unicode U+1FA00–U+1FA6F pour
# afficher les pièces dans l'échiquier.
# Si faux, utilisation de la première lettre de chaque pièce, suivie
# de la première lettre indiquant la couleur de la pièce pour l'affichage
# des pièces dans l'échiquier.
# Ce paramètre peut être désactivé par l'utilisation du paramètre de commande
# "--sans-unicode" lors de l'exécution du script principal.
UTILISER_SYMBOLES_DE_PIECES_UNICODE: bool = True
DIMENSIONS_PLATEAU: int = 4

## position.py
#'''
#Module contenant le code pour les différents modes de représentation d'une
#position dans le jeu (typiquement, une Coordonnee ou un tuple (int, int)).
#'''

class Colonne(enum.IntEnum):
    """Représente une colonne de l'échiquier dans sa représentation algébrique."""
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
    """Représente une traverse de l'échiquier dans sa représentation algébrique.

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

    def __repr__(self):
        return f"{self.colonne!r}{self.traverse!r}"

Position = Coordonnees | tuple[int, int]


## piece.py
#'''
#Module contenant le code pour représenter les pièces du jeu.
#'''

class Type(enum.IntEnum):
    """Type d'une pièce d'échecs."""
    Pion = 1
    Cavalier = 2
    Fou = 3
    Tour = 4
    Dame = 5
    Roi = 6

class Couleur(enum.IntEnum):
    """Couleur d'une pièce d'échecs."""
    Noir = 1
    Blanc = 2

@dataclasses.dataclass(frozen=True)
class Piece:
    """Pièce du jeu d'échecs, avec joli affichage."""
    type: Type
    couleur: Couleur

    @classmethod
    def creer_par_string(cls, string: str) -> "Piece":
        """Instancie une Piece à partir d'une chaîne de caractères.

        DOIT LANCER UNE EXCEPTION (LAQUELLE?).
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        if UTILISER_SYMBOLES_DE_PIECES_UNICODE:
            return {
                Type.Pion: { Couleur.Noir: ' ♟ ', Couleur.Blanc: ' ♙ ' },
                Type.Cavalier: { Couleur.Noir: ' ♞ ', Couleur.Blanc: ' ♘ ' },
                Type.Fou: { Couleur.Noir: ' ♝ ', Couleur.Blanc: ' ♗ ' },
                Type.Tour: { Couleur.Noir: ' ♜ ', Couleur.Blanc: ' ♖ ' },
                Type.Dame: { Couleur.Noir: ' ♛ ', Couleur.Blanc: ' ♕ ' },
                Type.Roi: { Couleur.Noir: ' ♚ ', Couleur.Blanc: ' ♔ ' },
            }[self.type][self.couleur]
        else:
            return {
                Type.Pion: { Couleur.Noir: ' Pn', Couleur.Blanc: ' Pb' },
                Type.Cavalier: { Couleur.Noir: ' Cn', Couleur.Blanc: ' Cb' },
                Type.Fou: { Couleur.Noir: ' Fn', Couleur.Blanc: ' Fb' },
                Type.Tour: { Couleur.Noir: ' Tn', Couleur.Blanc: ' Tb' },
                Type.Dame: { Couleur.Noir: ' Dn', Couleur.Blanc: ' Db' },
                Type.Roi: { Couleur.Noir: ' Rn', Couleur.Blanc: ' Rb' }
            }[self.type][self.couleur]

## utils.py
#'''
#Module de fonctions et classes utilitaires.
#'''

def position_vers_coordonnees(position: Position) -> Coordonnees:
    """Fonction de conversion d'une Position en une Coordonnees."""
    if isinstance(position, Coordonnees):
        return position
    # On est en présence d'un tuple (Traverse, Colonne).
    return Coordonnees(Colonne(position[1]), Traverse(position[0]))

def printi(iterator: typing.Iterator) -> None:
    """Fonction permettant l'affichage d'un iterateur sous forme de liste."""
    print(list(iterator))


## echiquier.py
#'''
#Module contenant des classes pour représenter un échiquier, manipuler ses
#pièces et déterminer les coups possibles.
#'''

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

@dataclasses.dataclass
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

    def __setitem__(self, position: Position, case: Case) -> None:
        coordonnees = position_vers_coordonnees(position)
        self.plateau[coordonnees.traverse][coordonnees.colonne] = case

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

    def position_est_case_vide(self, position: Position) -> bool:
        """Retourne si la case correspondant à la position est vide ou non."""
        return self[position] is None

    def placer(self, piece: Piece, position: Position) -> None:
        """Place une nouvelle pièce sur l'échiquier à la position indiquée.

        Si l'échiquier possède déjà une pièce à la position donnée, cette
        méthode lance une exception `CaseDejaOccupee`.
        """
        if not self.position_est_case_vide(position):
            raise CaseDejaOccupee(f"{position}: {self[position]}")
        self[position] = piece

    def deplacer(
            self,
            position_initiale: Position,
            position_finale :Position) -> None:
        """Déplace une pièce sur l'échiquier d'une position à l'autre.

        Cette méthode peut échouer en lançant une exception `CoupInvalide`.

        Si aucune pièce ne se trouve sur la position initiale, cette méthode
        lance une exception `CoupAPartirDeCaseVide`.

        Si le déplacement final ne constitue pas un coup jouable par la pièce
        se trouvant sur la position initiale, cette méthode lance une exception
        `CoupIllegal`.
        """
        piece: Case = self[position_initiale]
        if piece is None:
            raise CoupAPartirDeCaseVide(str(position_initiale))
        coups_possibles = self.generer_coups_possibles(position_initiale)
        position_finale = position_vers_coordonnees(position_finale)
        if position_finale not in coups_possibles:
            raise CoupIllegal(
                    f"{position_finale} n'appartient pas à: {coups_possibles}")
        self[position_finale] = piece
        self[position_initiale] = None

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

    # TODO: supprimer la vérification dans echiquier en vérifiant
    #       plus en amont dans le code ?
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
        # Garder ce code verbeux sinon le type-checker pleure.
        piece1: Case = self[position1]
        piece2: Case = self[position2]
        if piece1 is None or piece2 is None:
            return False
        return piece1.couleur is piece2.couleur

    # TODO: supprimer la vérification dans echiquier en vérifiant
    #       plus en amont dans le code ?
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
        return not self.positions_sont_alliees(position1, position2)

    def generer_coups_possibles(
            self,
            position: Position) -> typing.Iterator[Coordonnees]:
        """
        Retourne un générateur contenant tous les coups possibles pour une
        pièce se trouvant à la position indiquée.

        Si aucune pièce ne se trouve sur la position initiale, cette méthode
        lance une exception `CoupAPartirDeCaseVide`.
        """
        piece: Case = self[position]
        if piece is None:
            raise CoupAPartirDeCaseVide(str(position))
        x_i, y_i = dataclasses.astuple(position_vers_coordonnees(position))

        def generer_coups_axiaux(
                delta_y: int,
                delta_x: int) -> typing.Iterator[Position]:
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

        def generer_coups_pion() -> typing.Iterator[Position]:
            coups_verticaux = filter(
                    self.position_est_case_vide,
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

        def generer_coups_cavalier() -> typing.Iterator[Position]:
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

        def generer_coups_fou() -> typing.Iterator[Position]:
            return itertools.chain.from_iterable(
                    (generer_coups_axiaux(delta_y, delta_x)
                     for delta_y in (+1, -1)
                     for delta_x in (+1, -1)))

        def generer_coups_tour() -> typing.Iterator[Position]:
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

        def generer_coups_roi() -> typing.Iterator[Position]:
            return itertools.filterfalse(
                    functools.partial(self.positions_sont_alliees, position),
                    filter(
                        self.position_est_dans_echiquier,
                        ((y_i + y, x_i + x)
                        for x in (-1, 0, +1)
                        for y in (-1, 0, +1)
                        if (x, y) != (0, 0))))

        return map(lambda item: Coordonnees(Colonne(item[1]),
                                            Traverse(item[0])),
                   {
                       Type.Pion: generer_coups_pion(),
                       Type.Cavalier: generer_coups_cavalier(),
                       Type.Fou: generer_coups_fou(),
                       Type.Tour: generer_coups_tour(),
                       Type.Dame: itertools.chain(
                           generer_coups_fou(),
                           generer_coups_tour()),
                       Type.Roi: generer_coups_roi()
                   }[piece.type])


## io.py
#'''
#Module pour les opérations d'entrée/sortie sur les descripteurs de fichier
#standards, entre le code et l'utilisateur du programme.
#'''

IntEnumSubType = typing.TypeVar('IntEnumSubType', bound=enum.IntEnum)

def lire_choix_utilisateur_intenum(
        message: str,
        intenum_choix: type[IntEnumSubType]) -> IntEnumSubType:
    """Demande à l'utilisateur de faire un choix sur l'entrée standard.

    Cette fonction crée une liste de choix possibles à partir d'une énumération
    entière et demande à l'utilisateur d'entrer un nombre représentant une des
    valeurs de cette énumération.
    La fonction est bloquante et questionne l'utilisateur tant que celui-ci
    n'a pas tapé une des valeurs entières de l'énumération, envoyé un caractère
    de fin de fichier ou un signal d'interruption clavier.
    """
    liste_choix = ' / '.join([f"{x.name} = {x.value}" for x in intenum_choix])
    while True:
        try:
            print(f"{message} ({liste_choix}): ", end='')
            choix_entier = int(input())
            if choix_entier not in intenum_choix:
                print('Erreur: la valeur entrée ne fait pas partie '
                      'des choix possibles.')
                continue
            return intenum_choix(choix_entier)
        except ValueError:
            print("Erreur: la valeur entrée n'est pas entière.")
        except EOFError:
            print('\nCaractère de fin de fichier lu.'
                  "Fin d'exécution du programme.")
            sys.exit(0)
        except KeyboardInterrupt:
            print("\nSignal d'interruption reçu."
                  "Fin d'exécution du programme.")
            sys.exit(0)


## jeu.py
@dataclasses.dataclass
class Jeu:
    """
        Classe représentant une partie de ChessQuito.

        Dans cette classe, on conserve les variables nécessaires au déroulement du jeu.
    """
    echiquier: Echiquier
    piecesBlanchesRestantes: list[Piece]
    piecesNoiresRestantes: list[Piece]
    estTourIA: bool
    couleurAdversaire: Couleur
    couleurIA: Couleur
    nb_pieces: int = 0
    nb_deplacements_sans_prise: int = 0
    initialisationFinie: bool = False

    def placer(self, piece: Piece, position: Position) -> 'Jeu':
        estPieceBlancheRestante = piece in self.piecesBlanchesRestantes
        estPieceNoireRestante = piece in self.piecesNoiresRestantes
        if(estPieceBlancheRestante or estPieceNoireRestante) :
            self.echiquier.placer(piece, position)
            self.nb_pieces += 1
            if(self.nb_pieces == 8):
                self.initialisationFinie = True
            if(estPieceBlancheRestante):
                self.piecesBlanchesRestantes.remove(piece)
            else :
                self.piecesNoiresRestantes.remove(piece)
        else :
            print("pièce déjà placée")
        # TODO: retourner un nouveau Jeu modifié
        return self

    def deplacer(self,
                 position_initiale: Position,
                 position_finale: Position) -> 'Jeu':
        self.echiquier.deplacer(position_initiale, position_finale)
        # TODO: retourner un nouveau Jeu modifié
        return self

    def coupsPossibles(self) -> list[tuple[Coordonnees, Coordonnees]]:
        if(self.estFini()):
            return []
        else:
            resultat: list[tuple[Coordonnees, Coordonnees]] = []
            for i in range(4):
                for j in range(4):
                    # puis calculer les coups possibles selon les déplacements valides de chaque pièces
                    if self.initialisationFinie :
                        continue
                        # itérer sur les pièces du joueur sur le plateau
                    else:
                        continue
                        # itérer sur les pièces du joueur restantes à placer
            return resultat

    def estFini(self) -> bool:
        return self.initialisationFinie and \
                (self.nb_deplacements_sans_prise == 5 or self.nb_pieces == 0)

    def piecesRestantesAdversaires(self) -> list[Piece]:
        if self.couleurAdversaire == Couleur.Blanc :
            return self.piecesBlanchesRestantes
        else :
            return self.piecesNoiresRestantes

type Score = float

def gagner(jeu: Jeu) -> Score:
    score = 0
    if jeu.estTourIA : 
        couleur = jeu.couleurIA
    else :
        couleur = jeu.couleurAdversaire
    for i in range(DIMENSIONS_PLATEAU):
        for j in range(DIMENSIONS_PLATEAU):
            if not jeu.echiquier.position_est_case_vide((i,j)) :
                piece = jeu.echiquier[(i,j)]
                if piece.couleur == couleur :
                    score += piece.type
                else :
                    score -= piece.type
    return score

def valMax(
        jeu: Jeu,
        alpha: Score,
        beta: Score) -> tuple[Score, tuple[Coordonnees, Coordonnees] | None]:
    # si c'est un état terminal
    # on retourne le meilleur score obtenu
    score = gagner(jeu)
    if score != 0 :
        return score, None

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0, None

    scoreMax = -2.0
    coupMax = -1.0 # i.e. Nimp
    for coup in lesCoups :
        coordDebut, coordFin = coup
        if(jeu.initialisationFinie):
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else:
            # TODO: corriger l'arité de l'appel de fonction
            prochainJeu = jeu.placer(coordFin)
        score, _  = valMin(prochainJeu,alpha,beta)
        if score > scoreMax :
            scoreMax = score
            coupMax = coup
        alpha = max(alpha, scoreMax)
        if beta <= alpha :
            break
    return scoreMax, coupMax

def valMin(
        jeu: Jeu,
        alpha: Score,
        beta: Score) -> tuple[Score, tuple[Coordonnees, Coordonnees] | None]:
    score = gagner(jeu)
    if score != 0 :
        return score, None

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0, None

    coupMin = -1.0
    for coup in lesCoups :
        coordDebut, coordFin = coup
        if(jeu.initialisationFinie):
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else:
            # TODO: corriger l'arité de l'appel de fonction
            prochainJeu = jeu.placer(coordFin)
        score,_= valMax(prochainJeu,alpha,beta)
        # TODO: définir scoreMin avant de l'utiliser
        if score < scoreMin :
            scoreMin = score
            # TODO: type de coupMin incompatible avec coup
            coupMin = coup
        beta = min(beta, scoreMin)
        if beta <= alpha :
            break
    return scoreMin, coupMin

class Version(enum.IntEnum):
    REINE = 1
    REINE_PION = 2
    REINE_ROI = 3

class PremierJoueur(enum.IntEnum):
    IA = 0
    VOUS = 1

class CouleursDisponibles(enum.IntEnum):
    BLANC = 0
    NOIR = 1

def tableauPiecesEnIntEnum(nom: str, tableau: list[Piece]) -> type[enum.IntEnum]:
    return enum.IntEnum(nom, {f'{elt}' : elt.type.value for elt in tableau})


def lireCoordonnees():
    colonnesValides = ['a', 'b', 'c', 'd']
    traversesValides = ['1', '2', '3', '4']
    while True:
        try:
            choix_coordonnes= str(input()).replace(" ", "").lower()
            if len(choix_coordonnes) != 2:
                print("Nombre de caractères différents de 2.")
                continue
            colonne = choix_coordonnes[0]
            traverse = choix_coordonnes[1]
            if colonne not in colonnesValides or traverse not in traversesValides:
                print('Erreur: la valeur entrée ne fait pas partie '
                      'des choix possibles.')
                continue
            return choix_coordonnes
        except ValueError:
            print("Erreur: la valeur entrée n'est pas entière.")
        except EOFError:
            print('\nCaractère de fin de fichier lu.'
                  "Fin d'exécution du programme.")
            sys.exit(0)
        except KeyboardInterrupt:
            print("\nSignal d'interruption reçu."
                  "Fin d'exécution du programme.")
            sys.exit(0)

def jouerPartie() -> None:
    version = lire_choix_utilisateur_intenum(
            "Quelle version voulez-vous jouer ?",
            Version)

    reponse = lire_choix_utilisateur_intenum(
            "Qui commence en premier ?",
            PremierJoueur)
    
    couleur = lire_choix_utilisateur_intenum(
            "Quelle couleur de pièces choisissez-vous ?",
            CouleursDisponibles)

    #Peu importe les versions, il y a toujours ces 3 mêmes pièces
    piecesBlanchesRestantes = [
            Piece(Type.Tour, Couleur.Blanc),
            Piece(Type.Fou, Couleur.Blanc),
            Piece(Type.Cavalier, Couleur.Blanc)]
    piecesNoiresRestantes = [
            Piece(Type.Tour, Couleur.Noir),
            Piece(Type.Fou, Couleur.Noir),
            Piece(Type.Cavalier, Couleur.Noir)]
    match version :
        case Version.REINE :
            piecesBlanchesRestantes.append(Piece(Type.Dame, Couleur.Blanc))
            piecesNoiresRestantes.append(Piece(Type.Dame, Couleur.Noir))
        case Version.REINE_PION :
            piecesBlanchesRestantes.append(Piece(Type.Pion, Couleur.Blanc))
            piecesNoiresRestantes.append(Piece(Type.Pion, Couleur.Noir))
        case Version.REINE_ROI :
            piecesBlanchesRestantes.append(Piece(Type.Roi, Couleur.Blanc))
            piecesNoiresRestantes.append(Piece(Type.Roi, Couleur.Noir))

    estTourIA = reponse == PremierJoueur.IA

    match couleur :
        case CouleursDisponibles.BLANC :
            couleurAdversaire = Couleur.Blanc
            couleurIA = Couleur.Noir
        case CouleursDisponibles.NOIR:
            couleurAdversaire = Couleur.Noir
            couleurIA = Couleur.Blanc

    jeu = Jeu(Echiquier.creer_vierge(),
              piecesBlanchesRestantes,
              piecesNoiresRestantes,
              estTourIA,
              couleurAdversaire,
              couleurIA)

    print("******* Bascule dans le game *****")
    jeu.echiquier.afficher()

    while not jeu.estFini():
        if jeu.estTourIA: #Partie non fonctionnelle
            print("*******IA*******")
            score, coup = valMax(jeu, -math.inf, math.inf)
            if jeu.initialisationFinie:
                if coup is None:
                    # TODO: meilleur message ?
                    raise RuntimeError("Partie terminée prématuremment")
                jeu.deplacer(coup[0], coup[1])
            else:
                jeu.placer(coup[0], coup[1])
            jeu.estTourIA = False
            jeu.echiquier.afficher()
        else:
            print("*******VOUS*******")
            if jeu.initialisationFinie:

                print("Saisie des coordonnées de la pièce à déplacer : \n")
                coordDepart = lireCoordonnees()
                print()

                print("Saisie des coordonnées de sa future case : \n")
                coordFinal = lireCoordonnees()
                jeu.deplacer(Coordonnees.creer_par_notation(coordDepart), Coordonnees.creer_par_notation(coordFinal))

            else:
                print("Voici les pièces restantes à placer : ")
                print(jeu.piecesRestantesAdversaires())
                typeAPlacer = lire_choix_utilisateur_intenum(
                        "Choisisser la pièce : ",
                        tableauPiecesEnIntEnum(
                            "PiecesBlanchesRestantes",
                            jeu.piecesRestantesAdversaires()))
                print("Saisie des coodonnées de la pièce à placer : ")
                coordDepart = lireCoordonnees()

                pieceAPlacer = Piece(Type(typeAPlacer), jeu.couleurAdversaire)
                
                jeu.placer(pieceAPlacer, Coordonnees.creer_par_notation(coordDepart))
            jeu.estTourIA = True
            jeu.echiquier.afficher()               

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument(
            '-s',
            '--sans-unicode',
            help="utilise des lettres latines pour l'affichage des pièces",
            action='store_true')
    parser.add_argument(
            '-t',
            '--test-positions',
            help='argument permettant de lancer des tests positionnels '
                 '(à supprimer plus tard)',
            action='store_true')
    args = parser.parse_args()
    if args.sans_unicode:
        UTILISER_SYMBOLES_DE_PIECES_UNICODE = False
    if args.test_positions:
        echiquier = Echiquier.creer_vierge()
        tour = Piece(Type.Tour, Couleur.Blanc)
        cavalier = Piece(Type.Cavalier, Couleur.Noir)

        echiquier.placer(tour, Coordonnees.creer_par_notation('a4'))
        echiquier.placer(cavalier, Coordonnees.creer_par_notation('d2'))
        echiquier.placer(
                Piece(Type.Tour, Couleur.Noir),
                Coordonnees.creer_par_notation('c2'))
        echiquier.placer(
                Piece(Type.Pion, Couleur.Noir),
                Coordonnees.creer_par_notation('c4'))
        echiquier.placer(
                Piece(Type.Fou, Couleur.Blanc),
                Coordonnees.creer_par_notation('a2'))
        echiquier.placer(
                Piece(Type.Pion, Couleur.Blanc),
                Coordonnees.creer_par_notation('c1'))
        echiquier.placer(
                Piece(Type.Roi, Couleur.Noir),
                Coordonnees.creer_par_notation('b2'))
        echiquier.afficher()

        # Quatre façons d'utiliser une Position avec generer_coups_possibles:
        print('Coups pour c1')
        printi(echiquier.generer_coups_possibles(
            Coordonnees.creer_par_notation('c1')))
        print('Coups pour a2')
        printi(echiquier.generer_coups_possibles(
            Coordonnees(Colonne(0), Traverse(2))))
        print('Coups pour d2')
        printi(echiquier.generer_coups_possibles(
            Coordonnees(Colonne.D, Traverse.DEUX)))
        print('Coups pour c2')
        printi(echiquier.generer_coups_possibles((2, 2)))



    jouerPartie()
