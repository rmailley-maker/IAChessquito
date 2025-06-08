'''
Module contenant l'implantation de l'algorithme alpha-beta, ses heuristiques,
ainsi que les classes de gestion des états du jeu.
'''

import argparse
import copy
import dataclasses
import enum
import math
import typing

from .config import DIMENSIONS_PLATEAU
from .echiquier import Case, Echiquier
from .io import lire_choix_utilisateur
from .piece import Couleur, Piece, Type
from .position import Colonne, Coordonnees, Position, Traverse
from .utils import printi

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

    @staticmethod
    def construireJeu(jeu) -> 'Jeu':
        nouveauEchiquier = Echiquier.deepcopyEchiquier(jeu.echiquier)
        nouveauPiecesBlanchesRestantes = copy.deepcopy(jeu.piecesBlanchesRestantes)
        nouveauPiecesNoiresRestantes = copy.deepcopy(jeu.piecesNoiresRestantes)
        return Jeu(nouveauEchiquier
                   , nouveauPiecesBlanchesRestantes
                   , nouveauPiecesNoiresRestantes
                   , jeu.estTourIA
                   , jeu.couleurAdversaire
                   , jeu.couleurIA
                   , jeu.nb_pieces
                   , jeu.nb_deplacements_sans_prise, )


    def placer(self, piece: Piece, position: Position) -> 'Jeu':
        nouveauJeu = Jeu.construireJeu(self)
        estPieceBlancheRestante = piece in nouveauJeu.piecesBlanchesRestantes
        estPieceNoireRestante = piece in nouveauJeu.piecesNoiresRestantes
        if(estPieceBlancheRestante or estPieceNoireRestante) :
            nouveauJeu.echiquier.placer(piece, position)
            nouveauJeu.nb_pieces += 1
            if(nouveauJeu.nb_pieces == 8):
                nouveauJeu.initialisationFinie = True
            if(estPieceBlancheRestante):
                nouveauJeu.piecesBlanchesRestantes.remove(piece)
            else :
                nouveauJeu.piecesNoiresRestantes.remove(piece)
        else :
            print("pièce déjà placée")
        return nouveauJeu

    def deplacer(self,
                 position_initiale: Position,
                 position_finale: Position) -> 'Jeu':
        nouveauJeu = Jeu.construireJeu(self)
        nouveauJeu.echiquier.deplacer(position_initiale, position_finale)
        return nouveauJeu

    def coupsPossibles(self) -> list[tuple[Coordonnees, Coordonnees]] | list[tuple[Piece, Coordonnees]]:
        if(self.estFini()):
            return []
        else:
            # TODO: retype-checker ceci plus tard
            #resultat: list[tuple[Coordonnees, Coordonnees]] | list[tuple[Piece, Coordonnees]] = []
            resultat: typing.Any = []
            for i in range(4):
                for j in range(4):
                    caseActuel : Case = self.echiquier.plateau[i][j]
                    if caseActuel is None:
                        continue
                    coordonnees : Coordonnees = Coordonnees(Colonne(i), Traverse(j))
                    # puis calculer les coups possibles selon les déplacements valides de chaque pièces
                    if self.initialisationFinie :
                        if self.echiquier.position_est_case_vide(coordonnees):
                            continue

                        estCouleurJoueurCourant : bool = (self.estTourIA and caseActuel.couleur == self.couleurIA) or \
                        (not(self.estTourIA) and caseActuel.couleur == self.couleurAdversaire)

                        if not(estCouleurJoueurCourant):
                            continue
                        resultat.extend([(coordonnees, coup) for coup in self.echiquier.generer_coups_possibles(coordonnees)])
                    else:
                        if not self.echiquier.position_est_case_vide(coordonnees):
                            print("Resultat skip car case déjà occupé")
                            continue
                        print("case ", caseActuel, " ajouté")
                        couleurJoueurCourant : Couleur
                        if(self.estTourIA):
                            couleurJoueurCourant = self.couleurIA
                        else:
                            couleurJoueurCourant = self.couleurAdversaire

                        piecesRestantes: list[Piece]
                        if(couleurJoueurCourant == Couleur.NOIR):
                            piecesRestantes = self.piecesNoiresRestantes
                        else:
                            piecesRestantes = self.piecesBlanchesRestantes

                        for piece in piecesRestantes:
                            resultat.append((piece, coordonnees))
            return resultat

    def estFini(self) -> bool:
        return self.initialisationFinie and \
                (self.nb_deplacements_sans_prise == 5 or self.nb_pieces == 0)

    def piecesRestantesAdversaires(self) -> list[Piece]:
        if self.couleurAdversaire == Couleur.BLANC :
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
        beta: Score) -> tuple[Score, tuple[Coordonnees, Coordonnees] | tuple[Piece, Coordonnees] | None]:
    # si c'est un état terminal
    # on retourne le meilleur score obtenu
    score = gagner(jeu)
    if score == 0 :
        return score, None

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0, None

    scoreMax = -2.0
    coupMax = -1.0 # i.e. Nimp
    for coup in lesCoups :
        
        if(jeu.initialisationFinie):
            coordDebut, coordFin = coup
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else:
            piece, coordPlacement = coup
            prochainJeu = jeu.placer(piece, coordPlacement)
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
    if score == 0 :
        return score, None

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0, None

    coupMin = -1.0
    scoreMin = math.inf
    for coup in lesCoups :
        if(jeu.initialisationFinie):
            coordDebut, coordFin = coup
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else:
            piece, coordPlacement = coup
            prochainJeu = jeu.placer(piece, coordPlacement)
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

def tableauPiecesEnIntEnum(
        nom: str,
        tableau: list[Piece]) -> type[enum.IntEnum]:
    return enum.IntEnum(nom, {f'{elt}' : elt.type.value for elt in tableau})

def jouerPartie() -> None:
    version = lire_choix_utilisateur(
            "Quelle version voulez-vous jouer ?",
            Version)

    reponse = lire_choix_utilisateur(
            "Qui commence en premier ?",
            PremierJoueur)

    couleur = lire_choix_utilisateur(
            "Quelle couleur de pièces choisissez-vous ?",
            Couleur)

    #Peu importe les versions, il y a toujours ces 3 mêmes pièces
    piecesBlanchesRestantes = [
            Piece(Type.TOUR, Couleur.BLANC),
            Piece(Type.FOU, Couleur.BLANC),
            Piece(Type.CAVALIER, Couleur.BLANC)]
    piecesNoiresRestantes = [
            Piece(Type.TOUR, Couleur.NOIR),
            Piece(Type.FOU, Couleur.NOIR),
            Piece(Type.CAVALIER, Couleur.NOIR)]
    match version :
        case Version.REINE :
            piecesBlanchesRestantes.append(Piece(Type.DAME, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.DAME, Couleur.NOIR))
        case Version.REINE_PION :
            piecesBlanchesRestantes.append(Piece(Type.PION, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.PION, Couleur.NOIR))
        case Version.REINE_ROI :
            piecesBlanchesRestantes.append(Piece(Type.ROI, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.ROI, Couleur.NOIR))

    estTourIA = reponse == PremierJoueur.IA

    couleurAdversaire = couleur
    match couleur :
        case Couleur.BLANC :
            couleurIA = Couleur.NOIR
        case Couleur.NOIR:
            couleurIA = Couleur.BLANC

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
                piece, coordDepart = coup
                jeu = jeu.placer(piece, coordDepart)
            jeu.estTourIA = False
            jeu.echiquier.afficher()
        else:
            print("*******VOUS*******")
            if jeu.initialisationFinie:

                coordDepart = lire_choix_utilisateur(
                        "Saisie des coordonnées de la pièce à déplacer",
                        Coordonnees)
                print()

                coordFinal = lire_choix_utilisateur(
                        "Saisie des coordonnées de sa future case",
                        Coordonnees)
                jeu = jeu.deplacer(coordDepart, coordFinal)

            else:
                print("Voici les pièces restantes à placer : ")
                print(jeu.piecesRestantesAdversaires())
                typeAPlacer = lire_choix_utilisateur(
                        "Choisisser la pièce : ",
                        tableauPiecesEnIntEnum(
                            "PiecesBlanchesRestantes",
                            jeu.piecesRestantesAdversaires()))
                coordDepart = lire_choix_utilisateur(
                        "Saisie des coordonnées de la pièce à placer",
                        Coordonnees)

                pieceAPlacer = Piece(Type(typeAPlacer), jeu.couleurAdversaire)

                jeu = jeu.placer(pieceAPlacer, coordDepart)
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
        Piece.definir_utiliser_symboles_de_pieces_unicode(False)
    if args.test_positions:
        echiquier = Echiquier.creer_vierge()
        tour = Piece(Type.TOUR, Couleur.BLANC)
        cavalier = Piece(Type.CAVALIER, Couleur.NOIR)

        echiquier.placer(tour, Coordonnees.creer_par_notation('a4'))
        echiquier.placer(cavalier, Coordonnees.creer_par_notation('d2'))
        echiquier.placer(
                Piece(Type.TOUR, Couleur.NOIR),
                Coordonnees.creer_par_notation('c2'))
        echiquier.placer(
                Piece(Type.PION, Couleur.NOIR),
                Coordonnees.creer_par_notation('c4'))
        echiquier.placer(
                Piece(Type.FOU, Couleur.BLANC),
                Coordonnees.creer_par_notation('a2'))
        echiquier.placer(
                Piece(Type.PION, Couleur.BLANC),
                Coordonnees.creer_par_notation('c1'))
        echiquier.placer(
                Piece(Type.ROI, Couleur.NOIR),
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
