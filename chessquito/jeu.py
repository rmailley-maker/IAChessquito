'''
Module contenant l'implantation de l'algorithme alpha-beta, ses heuristiques,
ainsi que les classes de gestion des états du jeu.
'''

import argparse
import copy
import dataclasses
import enum
import functools
import math
import multiprocessing
import multiprocessing.pool
import sys
import time
import typing

from .config import DIMENSIONS_PLATEAU, PROFONDEUR_ALPHA_BETA_MAX, \
                    TEMPS_LIMITE_NIVEAU, TEMPS_LIMITE_MAX
from .echiquier import Case, Echiquier, CaseDejaOccupee, \
                       CoupAPartirDeCaseVide, CoupIllegal
from .io import lire_choix_utilisateur
from .piece import Couleur, Piece, Type
from .position import Colonne, Coordonnees, Position, Traverse
from .utils import printi

class PiecePasBonneCouleur(Exception):
    """
    Exception lancée lors d'une tentative de déplacement d'une pièce n'appartenant
    pas au joueur actuelle.
    """

# Si Coup représente une position que pourra occuper une pièce donnée,
# un CoupJouable représente cette même position mais avec une information
# complémentaire permettant d'exécuter ce coup:
# - une Piece si la partie est en cours d'initialisation
# - une Coordonnees de départ si la partie est en cours
type CoupJouable = tuple[Coordonnees, Coordonnees] | tuple[Piece, Coordonnees]

# Type représentant les fonctions d'heuristiques.
# Une fonction d'heuristique prend un jeu en paramètre et l'évalue.
# Elle renvoie le score obtenu, et un booléen indiquant si c'est un état
# terminal ou non.
type Heuristique = typing.Callable[[Jeu], tuple[Score, bool]]

CASES_MILIEU: set[Position] = {(1,2), (2,1), (1,1), (2,2)}
CASES_COIN: set[Position] = {(0,0), (3,3), (0,3), (3,0)}

class Version(enum.IntEnum):
    REINE = 1
    REINE_PION = 2
    REINE_ROI = 3

class PieceDejaPlacee(Exception):
    """
    Exception lancée lors d'une tentative de placement d'une pièce alors
    que celle-ci avait déjà été placée (lors d'une initialisation de partie).
    """


@dataclasses.dataclass(frozen=True)
class Jeu:
    """
        Classe représentant une partie de ChessQuito.

        Dans cette classe, on conserve les variables nécessaires au déroulement du jeu.
    """
    echiquier: Echiquier
    piecesBlanchesRestantes: frozenset[Piece]
    piecesNoiresRestantes: frozenset[Piece]
    estTourIA: bool
    couleurAdversaire: Couleur
    couleurIA: Couleur
    version : Version
    nb_pieces: int = 0
    nb_deplacements_sans_prise: int = 0
    initialisationFinie: bool = False
    roiBlancEnEchec: bool = False
    roiNoirEnEchec: bool = False

    def reconstruire(
            self,
            echiquier=None,
            piecesBlanchesRestantes=None,
            piecesNoiresRestantes=None,
            estTourIA=None,
            nb_pieces=None,
            nb_deplacements_sans_prise=None,
            initialisationFinie=None,
            roiBlancEnEchec=None,
            roiNoirEnEchec=None) -> 'Jeu':
        """Retourne une copie du Jeu, avec certains de ses champs modifiés."""
        if echiquier is None:
            echiquier = self.echiquier
        if piecesBlanchesRestantes is None:
            piecesBlanchesRestantes = self.piecesBlanchesRestantes
        if piecesNoiresRestantes is None:
            piecesNoiresRestantes = self.piecesNoiresRestantes
        if estTourIA is None:
            estTourIA = self.estTourIA
        if nb_pieces is None:
            nb_pieces = self.nb_pieces
        if nb_deplacements_sans_prise is None:
            nb_deplacements_sans_prise = self.nb_deplacements_sans_prise
        if initialisationFinie is None:
            initialisationFinie = self.initialisationFinie
        if roiBlancEnEchec is None:
            roiBlancEnEchec = self.roiBlancEnEchec
        if roiNoirEnEchec is None:
            roiNoirEnEchec = self.roiNoirEnEchec
        return Jeu(
                echiquier,
                piecesBlanchesRestantes,
                piecesNoiresRestantes,
                estTourIA,
                self.couleurAdversaire,
                self.couleurIA,
                version=self.version,
                nb_pieces=nb_pieces,
                nb_deplacements_sans_prise=nb_deplacements_sans_prise,
                initialisationFinie=initialisationFinie,
                roiBlancEnEchec=roiBlancEnEchec,
                roiNoirEnEchec=roiNoirEnEchec)

    def __eq__(self, o):
        if not isinstance(o, Jeu):
            return NotImplemented
        return (self.echiquier == o.echiquier and
                self.piecesBlanchesRestantes == o.piecesBlanchesRestantes and
                self.piecesNoiresRestantes == o.piecesNoiresRestantes and
                self.estTourIA == o.estTourIA and
                self.couleurAdversaire == o.couleurAdversaire and
                self.couleurIA == o.couleurIA and
                self.version == o.version and
                self.nb_pieces == o.nb_pieces and
                self.nb_deplacements_sans_prise == \
                        o.nb_deplacements_sans_prise and
                self.initialisationFinie == o.initialisationFinie and
                self.roiBlancEnEchec == o.roiBlancEnEchec and
                self.roiNoirEnEchec == o.roiNoirEnEchec)

    def placer(self, piece: Piece, position: Position) -> 'Jeu':
        nouveauPiecesBlanchesRestantes = self.piecesBlanchesRestantes
        nouveauPiecesNoiresRestantes = self.piecesNoiresRestantes
        if piece in self.piecesBlanchesRestantes:
            nouveauPiecesBlanchesRestantes -= frozenset({ piece })
        elif piece in self.piecesNoiresRestantes:
            nouveauPiecesNoiresRestantes -= frozenset({ piece })
        else:
            raise PieceDejaPlacee(f"La pièce {piece} est déjà présente sur l'échiquier")
        nouveauNb_pieces = self.nb_pieces + 1
        nouveauInitialisationFinie = self.initialisationFinie
        if nouveauNb_pieces == 8:
            nouveauInitialisationFinie = True
        return self.reconstruire(
                echiquier=self.echiquier.placer(piece, position),
                piecesBlanchesRestantes=nouveauPiecesBlanchesRestantes,
                piecesNoiresRestantes=nouveauPiecesNoiresRestantes,
                estTourIA=not self.estTourIA,
                nb_pieces=nouveauNb_pieces,
                initialisationFinie=nouveauInitialisationFinie)

    def deplacer(self,
                 position_initiale: Position,
                 position_finale: Position) -> 'Jeu':
        if self.echiquier[position_initiale] is None :
            raise CoupAPartirDeCaseVide("Case Vide")
        if self.echiquier[position_initiale].couleur is not self.couleurActuelle() :
            raise PiecePasBonneCouleur("Cette pièce ne vous appartient pas")
        nouveauNb_deplacements_sans_prise = self.nb_deplacements_sans_prise
        nouveauEchiquier, avecPrise = self.echiquier.deplacer(
                position_initiale,
                position_finale)
        if avecPrise:
            nouveauNb_deplacements_sans_prise += 1
        else:
            nouveauNb_deplacements_sans_prise = 0
        nouveauRoiBlancEnEchec = self.roiBlancEnEchec
        nouveauRoiNoirEnEchec = self.roiNoirEnEchec
        # TODO: simplifier ce code dégueu
        if self.version is Version.REINE_ROI:
            # Cherche couleur adverse et si on peut se déplacer alors
            # c'est qu'on a retirer un potentiel précédent échec.
            if self.couleurActuelle() is Couleur.BLANC:
                couleurAdverse = Couleur.NOIR
                nouveauRoiBlancEnEchec = False
            else:
                couleurAdverse = Couleur.BLANC
                nouveauRoiNoirEnEchec = False
            # Met a jour le status de mise en echec adverse
            if nouveauEchiquier.roi_en_echec(couleurAdverse):
                if couleurAdverse is Couleur.BLANC:
                    nouveauRoiBlancEnEchec = True
                else:
                    nouveauRoiNoirEnEchec = True


        return self.reconstruire(
                echiquier=nouveauEchiquier,
                estTourIA=not self.estTourIA,
                nb_deplacements_sans_prise=nouveauNb_deplacements_sans_prise,
                roiBlancEnEchec=nouveauRoiBlancEnEchec,
                roiNoirEnEchec=nouveauRoiNoirEnEchec)

    def executerCoupJouable(self, coup: CoupJouable) -> 'Jeu':
        """Exécute un coup jouable en fonction de l'état de la partie.

        Dans le cas ou la partie est en cours d'initialisation, on place la
        Pièce, sinon on la déplace.
        """
        if self.initialisationFinie :
            return self.deplacer(*coup)
        else:
            return self.placer(*coup)

    def coupsJouablesPossibles(self) -> list[CoupJouable]:
        def calculerCoupsInitiaux(
                coordonnees: Coordonnees,
                resultat: list[CoupJouable]) -> None:
            couleurJoueurCourant : Couleur
            couleurJoueurCourant = self.couleurActuelle()

            # TODO: refactoriser cette fonction du démon
            piecesRestantes: frozenset[Piece]
            if(couleurJoueurCourant is Couleur.NOIR):
                piecesRestantes = self.piecesNoiresRestantes
                couleurJoueurAutre = Couleur.BLANC
            else:
                piecesRestantes = self.piecesBlanchesRestantes
                couleurJoueurAutre = Couleur.NOIR
            ajoutsResultat = []
            if (self.version is Version.REINE_ROI and
                len(piecesRestantes) == 4):
                ajoutsResultat.append(
                        (Piece(Type.ROI, couleurJoueurCourant), coordonnees))
            else:
                for piece in piecesRestantes:
                    ajoutsResultat.append((piece, coordonnees))
            if self.version is Version.REINE_ROI:
                # On ajoute seulement les coups ne créant pas de mise en échecs.
                for coupJouable in ajoutsResultat:
                    echiquierMenacant = self.echiquier.placer(*coupJouable)
                    if ((len(self.piecesBlanchesRestantes) +
                         len(self.piecesNoiresRestantes) == 8) or
                        ((not echiquierMenacant.roi_en_echec(couleurJoueurCourant))
                         and
                         (not echiquierMenacant.roi_en_echec(couleurJoueurAutre)))):
                        resultat.append(coupJouable)
            else:
                for coupJouable in ajoutsResultat:
                    resultat.append(coupJouable)

        def calculerCoupsPartieEnCours(
                coordonnees: Coordonnees,
                pieceActuelle: Piece,
                resultat: list[CoupJouable]) -> None:
            # TODO: revérifier cette condition, surtout estTourIA qui semble
            #       étrange et non symétrique avec l'autre fonction.
            #       Simplifiable ?
            estCouleurJoueurCourant : bool = \
                    (self.estTourIA and \
                    (pieceActuelle.couleur is self.couleurIA)) \
                    or \
                    ((not self.estTourIA) \
                    and (pieceActuelle.couleur is self.couleurAdversaire))

            if not estCouleurJoueurCourant:
                return
            for coup in self.echiquier.generer_coups_possibles(coordonnees):
                if self.version is Version.REINE_ROI:
                    echiquierMenacant, _ = self.echiquier.deplacer(
                            coordonnees,
                            coup,
                            tenir_compte_menace=False)
                    # Un déplacement ne peut pas mettre en échec son propre roi
                    # (surtout dans des situations d'attaque par découverte)
                    # TODO: utiliser couleurActuelle est correcte, ici ?
                    if echiquierMenacant.roi_en_echec(self.couleurActuelle()):
                        continue
                resultat.append((coordonnees, coup))
            #resultat.extend([(coordonnees, coup) for coup in coups])

        def privilegierMilieuEtCoins(coupJouable: CoupJouable) -> int:
            if self.initialisationFinie:
                coup, _ = coupJouable
            else:
                _, coup = coupJouable
            if coup in CASES_MILIEU:
                return 1
            elif coup in CASES_COIN:
                return 2
            else:
                return 3

        if(self.estFini()):
            return []
        else:
            resultat: list[CoupJouable] = []
            for i in range(DIMENSIONS_PLATEAU):
                for j in range(DIMENSIONS_PLATEAU):
                    coordonnees : Coordonnees = Coordonnees(
                            Colonne(i),
                            Traverse(j))
                    caseActuelle : Case = self.echiquier[coordonnees]
                    # puis calculer les coups possibles selon les déplacements
                    # valides de chaque pièces
                    if self.initialisationFinie :
                        if caseActuelle is None:
                            continue
                        calculerCoupsPartieEnCours(
                                coordonnees,
                                caseActuelle,
                                resultat)
                    else:
                        if caseActuelle is not None:
                            continue
                        calculerCoupsInitiaux(coordonnees, resultat)
            resultat.sort(key=privilegierMilieuEtCoins)
            return resultat

    def estFini(self) -> bool:
        match self.version :
            case Version.REINE :
                piecesBlanches, piecesNoires = \
                        self.nombresPiecesBlanchesNoiresSurPlateau()
                return (self.initialisationFinie and
                        (self.nb_deplacements_sans_prise == 5 or
                         piecesBlanches == 0 or
                         piecesNoires == 0))
            case Version.REINE_PION :
                piecesBlanches, piecesNoires = \
                        self.nombresPiecesBlanchesNoiresSurPlateau()
                return (self.initialisationFinie and
                        (self.nb_deplacements_sans_prise == 5 or
                         piecesBlanches == 0 or
                         piecesNoires == 0))
            case Version.REINE_ROI :
                return (self.initialisationFinie and
                        (self.nb_deplacements_sans_prise == 5 or
                        (self.echiquier.roi_en_echec(Couleur.BLANC) and
                          self.roiBlancEnEchec and
                          self.couleurActuelle() is Couleur.NOIR) or
                         (self.echiquier.roi_en_echec(Couleur.NOIR) and
                          self.roiNoirEnEchec and
                          self.couleurActuelle() is Couleur.BLANC)))


    def piecesRestantesAdversaires(self) -> frozenset[Piece]:
        if self.couleurAdversaire == Couleur.BLANC :
            return self.piecesBlanchesRestantes
        else :
            return self.piecesNoiresRestantes



    def nombresPiecesBlanchesNoiresSurPlateau(self) -> tuple[int,int]:
        piecesBlanches = 0
        piecesNoires = 0
        for i in range(DIMENSIONS_PLATEAU):
            for j in range(DIMENSIONS_PLATEAU):
                piece = self.echiquier[(i,j)]
                if piece is not None:
                    if piece.couleur is Couleur.BLANC :
                        piecesBlanches += 1
                    else :
                        piecesNoires += 1
        return piecesBlanches, piecesNoires

    def roiEnEchecEtMat(self,
                        couleurRoi : Couleur) -> bool :
        if couleurRoi is Couleur.BLANC :
            return self.echiquier.roi_en_echec(Couleur.BLANC) and self.roiBlancEnEchec
        else :
            return self.echiquier.roi_en_echec(Couleur.NOIR) and self.roiNoirEnEchec

    def couleurActuelle(self) -> Couleur :
        if self.estTourIA :
            return self.couleurIA
        else :
            return self.couleurAdversaire

    def valeurPiecesRestantes(self) -> tuple[int, int] :
        valeurPiecesBlanches = 0
        valeurPiecesNoires = 0
        for i in range(DIMENSIONS_PLATEAU):
            for j in range(DIMENSIONS_PLATEAU):
                piece = self.echiquier[(i, j)]
                if piece is None :
                    continue
                if piece.couleur is Couleur.BLANC :
                    valeurPiecesBlanches += piece.type
                else :
                    valeurPiecesNoires += piece.type
        return valeurPiecesBlanches, valeurPiecesNoires

    def gagner(self) -> str :
        """
            Cette fonction renvoit le print final du jeu pour savoir qui a gagné.
            Cette fonction est appelée seulement quand le jeu est fini.
        """
        messageFin : str = ""
        valeursPiecesBlanches, valeursPiecesNoires = self.valeurPiecesRestantes()
        couleurGagnante : Couleur = None
        couleurPerdante : Couleur = None
        if self.nb_deplacements_sans_prise == 5 :
            messageFin += "5 déplacements sans prise ont eu lieu. \n"

        if self.version is Version.REINE_ROI and self.nb_deplacements_sans_prise < 5:
            try :
                if self.roiEnEchecEtMat(self.couleurAdversaire) :
                    couleurGagnante = self.couleurIA
                    couleurPerdante = self.couleurAdversaire
            except(RuntimeError):
                pass

            try :
                if self.roiEnEchecEtMat(self.couleurIA) :
                    couleurGagnante = self.couleurAdversaire
                    couleurPerdante = self.couleurIA
            except(RuntimeError):
                pass

            if couleurPerdante is not None:
                messageFin += f"Le roi {couleurPerdante.name} est en échec et mat. \n"
            else :
                coups = self.coupsJouablesPossibles()

                if len(coups) == 0:
                    couleurActuelle : Couleur = self.couleurActuelle()
                    messageFin += f"Les {couleurActuelle.name} sont en PAT.\n"
                    if couleurActuelle is Couleur.BLANC :
                        couleurGagnante = Couleur.NOIR
                    else :
                        couleurGagnante = Couleur.BLANC
        else :
            if valeursPiecesBlanches == valeursPiecesNoires :
                messageFin += f"BLANC : {valeursPiecesBlanches} pts, NOIR : {valeursPiecesNoires} pts. \n"
                return messageFin + "MATCH NUL !"
            elif valeursPiecesBlanches > valeursPiecesNoires :
                couleurGagnante = Couleur.BLANC
            else :
                couleurGagnante = Couleur.NOIR

            messageFin += f"BLANC : {valeursPiecesBlanches} pts, NOIR : {valeursPiecesNoires} pts. \n"
        return messageFin + f"Les {couleurGagnante.name} ont gagné."


type Score = float

def evaluer_deplacements(jeu: Jeu) -> tuple[Score, bool]:
    score : Score = 0
    if jeu.estFini() :
        if jeu.version is Version.REINE_ROI :
            if jeu.echiquier.roi_en_echec(jeu.couleurActuelle()) :
                # TODO: fixer valeur de bonus
                if jeu.estTourIA :
                    score -= 1000
                else :
                    score += 1000
        valeurPiecesBlanches, valeurPiecesNoires = jeu.valeurPiecesRestantes()
        positif_pour_noir = 1 if jeu.couleurIA is Couleur.NOIR else -1

        if ((valeurPiecesBlanches == 0 and jeu.couleurAdversaire is Couleur.BLANC) or
            (valeurPiecesNoires == 0 and jeu.couleurAdversaire is Couleur.NOIR)) : 
            score += 2000
        
        if valeurPiecesBlanches < valeurPiecesNoires :
            score += valeurPiecesNoires * 10 * positif_pour_noir
        else :
            score += valeurPiecesBlanches * 10 * (-positif_pour_noir)


    for i in range(DIMENSIONS_PLATEAU):
        for j in range(DIMENSIONS_PLATEAU):
            piece = jeu.echiquier[(i,j)]
            if piece is not None:
                if piece.couleur is jeu.couleurIA:
                    signe = 1
                else:
                    signe = -1
                if (i, j) in CASES_MILIEU :
                    score += 1 * signe

                # TODO: utiliser la menace adverse/allié au lieu de ça
                #       le correctif est temporaire et peut-être faux
                if jeu.couleurIA is Couleur.NOIR:
                    couleurAdversaire = Couleur.BLANC
                else:
                    couleurAdversaire = Couleur.NOIR
                score += jeu.echiquier.calcule_niveau_menace(
                        (i,j),
                        jeu.couleurIA) * signe
                score -= jeu.echiquier.calcule_niveau_menace(
                        (i,j),
                        couleurAdversaire) * signe

                #On peut ajouter un bonus pour la mobilité de la pièce
                coups_possibles = jeu.echiquier.generer_coups_possibles((i,j))
                score += len(list(coups_possibles)) * signe

                score += piece.type * signe
    return score, jeu.estFini()

def calculer_score_placement(piece:Piece) -> Score:
    return (Type.ROI - piece.type) * 100

def evaluer_placements(jeu:Jeu) -> tuple[Score, bool]:
    score : Score = 0

    for i in range(DIMENSIONS_PLATEAU):
        for j in range(DIMENSIONS_PLATEAU):
            piece = jeu.echiquier[(i,j)]
            if piece is not None:
                if piece.couleur is jeu.couleurIA:
                    signe = 1
                else:
                    signe = -1
                if (i,j) in CASES_MILIEU:
                    score += 1 * signe
                score += calculer_score_placement(piece) * signe
                # TODO: utiliser la menace adverse/allié au lieu de ça
                #       le correctif est temporaire et peut-être faux
                if jeu.couleurIA is Couleur.NOIR:
                    couleurAdversaire = Couleur.BLANC
                else:
                    couleurAdversaire = Couleur.NOIR
                score -= jeu.echiquier.calcule_niveau_menace(
                        (i,j),
                        jeu.couleurIA) * signe
                score += jeu.echiquier.calcule_niveau_menace(
                        (i,j),
                        couleurAdversaire) * signe
    return score, jeu.initialisationFinie


@functools.cache
def valMax(
        jeu: Jeu,
        alpha: Score,
        beta: Score,
        profondeur: int,
        heuristique : Heuristique) -> tuple[Score, CoupJouable | None]:
    # si c'est un état terminal
    # on retourne le meilleur score obtenu
    score,quitter = heuristique(jeu)

    if quitter or profondeur == 0:
        return score, None

    lesCoups = jeu.coupsJouablesPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return score, None

    scoreMax = -math.inf
    coupMax = None
    for coup in lesCoups :
        prochainJeu = jeu.executerCoupJouable(coup)
        score, _  = valMin(prochainJeu,alpha,beta, profondeur-1, heuristique)
        if score > scoreMax :
            scoreMax = score
            coupMax = coup
        alpha = max(alpha, scoreMax)
        if beta <= alpha :
            break
    return scoreMax, coupMax

@functools.cache
def valMin(
        jeu: Jeu,
        alpha: Score,
        beta: Score,
        profondeur: int,
        heuristique : Heuristique) -> tuple[Score, CoupJouable | None]:

    score,quitter = heuristique(jeu)

    if quitter or profondeur == 0:
        return score, None

    lesCoups = jeu.coupsJouablesPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return score, None

    scoreMin = math.inf
    coupMin = None
    for coup in lesCoups :
        prochainJeu = jeu.executerCoupJouable(coup)
        score,_= valMax(prochainJeu,alpha,beta, profondeur - 1, heuristique)
        if score < scoreMin :
            scoreMin = score
            coupMin = coup
        beta = min(beta, scoreMin)
        if beta <= alpha :
            break
    return scoreMin, coupMin

class PremierJoueur(enum.IntEnum):
    IA = 0
    VOUS = 1

#ici c'est un IntEnum au lieu d'un booléen afin d'éviter de modifier le code de io et de lire_choix_utilisateur
class PlacementIAOverride(enum.IntEnum):
    NON = 0
    OUI = 1

@dataclasses.dataclass
class JeuConfig:
    version: Version | None
    premier_joueur: PremierJoueur | None
    couleur_adversaire: Couleur | None
    temps_limite_niveau: int
    temps_limite_max: int
    profondeur_alpha_beta_max: int
    log_info: bool
    controller_placement_ia : bool | None

# NOTE: le type de retour de cette fonction ne peut pas être vérifié
#       statiquement car l'IntEnum est créée dynamiquement à l'exécution.
#       On ne le renseigne donc pas dans le "prototype" de la fonction.
def tableauPiecesEnIntEnum(nom: str, tableau: frozenset[Piece]):
    return enum.IntEnum(nom, {f'{elt}' : elt.type.value for elt in tableau})

def jouerPartie(jConfig: JeuConfig) -> None:
    if jConfig.version is None:
        jConfig.version = Version(
                lire_choix_utilisateur(
                    "Quelle version voulez-vous jouer ?",
                    Version))
    if jConfig.premier_joueur is None:
        jConfig.premier_joueur = PremierJoueur(
                lire_choix_utilisateur(
                    "Qui commence en premier ?",
                    PremierJoueur))

    if jConfig.couleur_adversaire is None:
        jConfig.couleur_adversaire = Couleur(
                lire_choix_utilisateur(
                    "Quelle couleur de pièces choisissez-vous ?",
                    Couleur))

    placementIAControlee : bool | None = jConfig.controller_placement_ia
    if placementIAControlee is None:
        placementIAControlee = PlacementIAOverride(lire_choix_utilisateur(
        "Souhaitez-vous prendre le contrôle du placement de l'ia ?",
        PlacementIAOverride
        )) is PlacementIAOverride.OUI

    print("Ia contrôlée : ", placementIAControlee)

    #Peu importe les versions, il y a toujours ces 3 mêmes pièces
    piecesBlanchesRestantes = [
            Piece(Type.TOUR, Couleur.BLANC),
            Piece(Type.FOU, Couleur.BLANC),
            Piece(Type.CAVALIER, Couleur.BLANC)]
    piecesNoiresRestantes = [
            Piece(Type.TOUR, Couleur.NOIR),
            Piece(Type.FOU, Couleur.NOIR),
            Piece(Type.CAVALIER, Couleur.NOIR)]
    match jConfig.version :
        case Version.REINE :
            piecesBlanchesRestantes.append(Piece(Type.DAME, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.DAME, Couleur.NOIR))
        case Version.REINE_PION :
            piecesBlanchesRestantes.append(Piece(Type.PION, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.PION, Couleur.NOIR))
        case Version.REINE_ROI :
            piecesBlanchesRestantes.append(Piece(Type.ROI, Couleur.BLANC))
            piecesNoiresRestantes.append(Piece(Type.ROI, Couleur.NOIR))

    estTourIA = jConfig.premier_joueur is PremierJoueur.IA

    match jConfig.couleur_adversaire :
        case Couleur.BLANC :
            couleurIA = Couleur.NOIR
        case Couleur.NOIR:
            couleurIA = Couleur.BLANC

    jeu = Jeu(Echiquier.creer_vierge(),
              frozenset(piecesBlanchesRestantes),
              frozenset(piecesNoiresRestantes),
              estTourIA,
              jConfig.couleur_adversaire,
              couleurIA,
              jConfig.version)

    print("******* Bascule dans le game *****")
    jeu.echiquier.afficher()

    while not jeu.estFini():
        if jeu.estTourIA: #Partie non fonctionnelle
            print("*******IA*******")
            if placementIAControlee and not jeu.initialisationFinie:
                jeu = gererInputPlacement(jeu.couleurIA, jeu)
                jeu.echiquier.afficher()

            else:
                temps_debut = time.time()
                meilleur_coup: CoupJouable
                if jeu.initialisationFinie:
                    print(f"Il y a eu actuellement {jeu.nb_deplacements_sans_prise} déplacements sans prise.")
                    heuristique = evaluer_deplacements
                else:
                    heuristique = evaluer_placements
                profondeur_atteinte = 0
                for profondeur in range(1, PROFONDEUR_ALPHA_BETA_MAX + 1):
                    if jConfig.log_info:
                        print(f"Nouvelle recherche de profondeur: {profondeur:2d},"
                          f" lancée après: {time.time() - temps_debut:2.3f}s")
                    with multiprocessing.pool.ThreadPool() as pool:
                        if (time.time() - temps_debut) > jConfig.temps_limite_max:
                            break
                        try:
                            score, coup = pool.apply_async(
                                    valMax,
                                    (jeu,
                                    -math.inf,
                                    math.inf,
                                    profondeur,
                                    heuristique)).get(
                                            timeout=jConfig.temps_limite_niveau)
                            # TODO: en cas de mat, on n'a pas de coups à jouer
                            #       mais ce n'est pas une partie terminée
                            #       prématurément donc il reste à implanter cette
                            #       condition (j'ai testé et sur un mat le jeu se
                            #       termine bien sur cette RuntimeError, ce qui est
                            #       "correct")
                            if coup is None and jeu.version is Version.REINE_ROI :
                                print(jeu.gagner())
                                sys.exit(1)
                            if coup is None:
                                # TODO: meilleur message ?
                                raise RuntimeError("Partie terminée prématurément")
                            meilleur_coup = coup
                            profondeur_atteinte = profondeur
                        except multiprocessing.TimeoutError:
                            break
                print(f"Profondeur max du coup calculé: {profondeur_atteinte:2d}")
                jeu = jeu.executerCoupJouable(meilleur_coup)
                jeu.echiquier.afficher()
                print(meilleur_coup[0], " -> ", meilleur_coup[1])
        else:
            if jeu.initialisationFinie:
                coups = jeu.coupsJouablesPossibles()

                if len(coups) == 0:
                    break
                print("*******VOUS*******")
                while True :
                    print(f"Il y a eu actuellement {jeu.nb_deplacements_sans_prise} déplacements sans prise.")
                    coordDepart = lire_choix_utilisateur(
                            "Saisie des coordonnées de la pièce à déplacer",
                            Coordonnees)
                    print()

                    coordFinal = lire_choix_utilisateur(
                            "Saisie des coordonnées de sa future case",
                            Coordonnees)

                    try :
                        jeu = jeu.deplacer(coordDepart, coordFinal)
                        break
                    except CoupAPartirDeCaseVide :
                        print()
                        print("******ERREUR*********")
                        print(f"La case {coordDepart} est vide. Veuillez resaissir une case : ")
                    except CoupIllegal :
                        print()
                        print("******ERREUR*********")
                        print(f"La position finale {coordFinal} de la pièce {jeu.echiquier[coordDepart]} n'est pas un coup possible.")
                    except PiecePasBonneCouleur :
                        print()
                        print("******ERREUR*****")
                        print(f"La pièce {jeu.echiquier[coordDepart]} ne vous appartient pas.")

            else:
                print("*******VOUS*******")
                jeu = gererInputPlacement(jeu.couleurAdversaire, jeu)
            jeu.echiquier.afficher()
    #permet d'afficher la couleur gagnante
    print("******FIN DU JEU******")
    print(jeu.gagner())

##Cette fonction a été crée dans le but de pouvoir réutiliser la réception d'input aussi bien côté joueur que côté ia durant le placement à la main.
def gererInputPlacement(couleur : Couleur, jeu:Jeu) -> Jeu:
    print("Voici les pièces restantes à placer : ")
    piecesRestantes = jeu.piecesBlanchesRestantes if couleur is Couleur.BLANC else jeu.piecesNoiresRestantes
    print(set(piecesRestantes))
    typeAPlacer = lire_choix_utilisateur(
            "Choisisser la pièce : ",
            tableauPiecesEnIntEnum(
                "PiecesBlanchesRestantes",
                piecesRestantes))
    while True :
        coordDepart = lire_choix_utilisateur(
                "Saisie des coordonnées de la pièce à placer",
                Coordonnees)

        pieceAPlacer = Piece(Type(typeAPlacer), couleur)

        try :
            return jeu.placer(pieceAPlacer, coordDepart)
        except CaseDejaOccupee :
            print()
            print("******ERREUR*********")
            print(f"La case {coordDepart} est déjà occupée. Veuillez resaissir une case : ")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument(
            '-s',
            '--sans-unicode',
            help="utilise des lettres latines pour l'affichage des pièces",
            action='store_true')
    parser.add_argument(
            '-n',
            '--temps-limite-niveau',
            help="change la limite de temps pour l'exécution d'une profondeur "
                 "donnée de alpha beta",
            default=TEMPS_LIMITE_NIVEAU)
    parser.add_argument(
            '-m',
            '--temps-limite-max',
            help="change la limite de temps pour l'exécution totale de "
                 "alpha beta",
            default=TEMPS_LIMITE_MAX)
    parser.add_argument(
            '-d',
            '--profondeur-max',
            help='change la profondeur max de recherche alpha-beta',
            default=PROFONDEUR_ALPHA_BETA_MAX)
    parser.add_argument(
            '-v',
            '--version',
            help='selectionne la version du jeu (Version)',
            default=None)
    parser.add_argument(
            '-p',
            '--premier-joueur',
            help='selectionne le premier joueur (PremierJoueur)',
            default=None)
    parser.add_argument(
            '-c',
            '--couleur-adversaire',
            help='selectionne la couleur du joueur adverse (Couleur)',
            default=None)
    parser.add_argument(
            '-l',
            '--log-info',
            help='baisse le niveau du logging au niveau de deboggage',
            action='store_true')
    parser.add_argument(
        '-r',
        '--controller-placement-ia',
        help="permet de configurer si le placement de l'ia est fait par elle-même ou par le joueur",
        default=None
    )
    args = parser.parse_args()
    if args.sans_unicode:
        Piece.definir_utiliser_symboles_de_pieces_unicode(False)
    try:
        if args.version is not None:
            args.version = Version(int(args.version))
        if args.premier_joueur is not None:
            args.premier_joueur = PremierJoueur(int(args.premier_joueur))
        if args.couleur_adversaire is not None:
            args.couleur_adversaire = Couleur(int(args.couleur_adversaire))
        if args.controller_placement_ia is not None:
            args.controller_placement_ia = args.controller_placement_ia == "1"

    except ValueError:
        print("Erreur: l'une des options de selection choisie ne fait pas "
              "partie des choix possibles.")
        sys.exit(1)
    jConfig: JeuConfig
    try:
        jConfig = JeuConfig(
                args.version,
                args.premier_joueur,
                args.couleur_adversaire,
                temps_limite_niveau=int(args.temps_limite_niveau),
                temps_limite_max=int(args.temps_limite_max),
                profondeur_alpha_beta_max=args.profondeur_max,
                log_info=args.log_info,
                controller_placement_ia=args.controller_placement_ia)
    except ValueError:
        print("Erreur: une des options de configurations temporelles passées "
              "n'est pas entière.")
        sys.exit(1)
    jouerPartie(jConfig)
