import unittest

from chessquito.echiquier import Echiquier
from chessquito.piece import Couleur, Piece, Type
from chessquito.position import Coordonnees
from chessquito.jeu import evaluer_placements, Jeu, Version

class EvaluerPlacementTestCase(unittest.TestCase):

    def test_echiquier_vide(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = [
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)],
                piecesNoiresRestantes= [
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)],
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        self.assertEqual( (0, False), evaluer_placements(self.jeu))

    def test_echiquier_un_allie(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        self.nouveauJeu = self.jeu.placer(
                Piece(Type.FOU, Couleur.NOIR),
                Coordonnees.creer_par_notation('a1'))
        #self.jeu.echiquier.afficher()
        self.assertEqual( (400,False) , evaluer_placements(self.nouveauJeu))

    def test_echiquier_un_allie_milieu(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        self.nouveauJeu = self.jeu.placer(
                Piece(Type.FOU, Couleur.NOIR),
                Coordonnees.creer_par_notation('b2'))
        #self.jeu.echiquier.afficher()
        self.assertEqual( (401,False), evaluer_placements(self.nouveauJeu))

class CalculValeursPiecesRestantes(unittest.TestCase):

    def test_echiquier_vide(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = [
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)],
                piecesNoiresRestantes= [
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)],
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        self.assertEqual((0, 0), self.jeu.valeurPiecesRestantes())

    def test_echiquier_non_vide(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        jeu1 = self.jeu.placer(
            Piece(Type.TOUR, Couleur.BLANC),
            Coordonnees.creer_par_notation('a4')
        )
        jeu2 = jeu1.placer(
            Piece(Type.FOU, Couleur.BLANC),
            Coordonnees.creer_par_notation('a3')
        )
        self.nouveauJeu = jeu2.placer(
            Piece(Type.CAVALIER, Couleur.NOIR),
            Coordonnees.creer_par_notation('b2')
        )
        self.assertEqual((6, 3), self.nouveauJeu.valeurPiecesRestantes())

class VerifierNombreDeDeplacementsSansPrise(unittest.TestCase):

    def test_deplacement_sans_prise(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        jeu1 = self.jeu.placer(
            Piece(Type.TOUR, Couleur.BLANC),
            Coordonnees.creer_par_notation('a4')
        )
        jeu2 = jeu1.placer(
            Piece(Type.FOU, Couleur.BLANC),
            Coordonnees.creer_par_notation('a3')
        )
        jeu3 = jeu2.placer(
            Piece(Type.CAVALIER, Couleur.NOIR),
            Coordonnees.creer_par_notation('b2')
        )

        nouveauJeu = jeu3.deplacer(Coordonnees.creer_par_notation('a4'),
                          Coordonnees.creer_par_notation('b4'))
        self.assertEqual(nouveauJeu.nb_deplacements_sans_prise, 1)

        nouveauJeuDeux = nouveauJeu.deplacer(Coordonnees.creer_par_notation('b2'),
                                     Coordonnees.creer_par_notation('d3'))

        self.assertEqual(2, nouveauJeuDeux.nb_deplacements_sans_prise)

class VerifierPrintFinJeu(unittest.TestCase):
    def test_echiquier_non_vide(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE)
        jeu1 = self.jeu.placer(
            Piece(Type.TOUR, Couleur.BLANC),
            Coordonnees.creer_par_notation('a4')
        )
        jeu2 = jeu1.placer(
            Piece(Type.FOU, Couleur.BLANC),
            Coordonnees.creer_par_notation('a3')
        )
        self.nouveauJeu = jeu2.placer(
            Piece(Type.CAVALIER, Couleur.NOIR),
            Coordonnees.creer_par_notation('b2')
        )
        self.assertEqual("BLANC : 6 pts, NOIR : 3 pts. \nLes BLANC ont gagné.", self.nouveauJeu.gagner())
    
    def test_echiquier_non_vide_avec_5_deplacements_sans_prise(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.DAME, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.DAME, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE,
                nb_deplacements_sans_prise=5)
        jeu1 = self.jeu.placer(
            Piece(Type.TOUR, Couleur.BLANC),
            Coordonnees.creer_par_notation('a4')
        )
        jeu2 = jeu1.placer(
            Piece(Type.FOU, Couleur.BLANC),
            Coordonnees.creer_par_notation('a3')
        )
        self.nouveauJeu = jeu2.placer(
            Piece(Type.CAVALIER, Couleur.NOIR),
            Coordonnees.creer_par_notation('b2')
        )
        self.assertEqual("5 déplacements sans prise ont eu lieu. \nBLANC : 6 pts, NOIR : 3 pts. \nLes BLANC ont gagné.", self.nouveauJeu.gagner())

    def test_version_reine_roi(self):
        self.jeu = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.ROI, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.ROI, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE_ROI)
        jeu1 = self.jeu.placer(
            Piece(Type.TOUR, Couleur.NOIR),
            Coordonnees.creer_par_notation('c3')
        )
        jeu2 = jeu1.placer(
            Piece(Type.ROI, Couleur.BLANC),
            Coordonnees.creer_par_notation('d4')
        )
        jeu3 = jeu2.placer(
            Piece(Type.FOU, Couleur.NOIR),
            Coordonnees.creer_par_notation('d2')
        )

        #déplacement des pièces pour mettre en échec le roi
        jeu4 = jeu3.reconstruire(estTourIA=True)
        jeu5 = jeu4.deplacer(Coordonnees.creer_par_notation('c3'),
                             Coordonnees.creer_par_notation('c4'))
        
        jeu6 = jeu5.reconstruire(estTourIA=True)
        self.nouveauJeu = jeu6.deplacer(Coordonnees.creer_par_notation('d2'),
                                        Coordonnees.creer_par_notation('c3'))
        
        self.nouveauJeu.echiquier.afficher()
        self.assertEqual("Le roi BLANC est en échec et mat. \nLes NOIR ont gagné.", self.nouveauJeu.gagner())
    
    def test_match_nul(self):
        self.jeu1 = Jeu(
                Echiquier.creer_vierge(),
                piecesBlanchesRestantes = frozenset([
                    Piece(Type.TOUR, Couleur.BLANC),
                    Piece(Type.FOU, Couleur.BLANC),
                    Piece(Type.CAVALIER, Couleur.BLANC),
                    Piece(Type.PION, Couleur.BLANC)]),
                piecesNoiresRestantes= frozenset([
                    Piece(Type.TOUR, Couleur.NOIR),
                    Piece(Type.FOU, Couleur.NOIR),
                    Piece(Type.CAVALIER, Couleur.NOIR),
                    Piece(Type.PION, Couleur.NOIR)]),
                estTourIA=True,
                couleurAdversaire=Couleur.BLANC,
                couleurIA=Couleur.NOIR,
                version=Version.REINE_PION)
        jeu2 = self.jeu1.placer(
            Piece(Type.PION, Couleur.NOIR),
            Coordonnees.creer_par_notation('c3')
        )
        self.nouveauJeu = jeu2.placer(
            Piece(Type.PION, Couleur.BLANC),
            Coordonnees.creer_par_notation('d4')
        )
        self.assertEqual("BLANC : 1 pts, NOIR : 1 pts. \nMATCH NUL !", self.nouveauJeu.gagner())

