import unittest

from chessquito.echiquier import Echiquier
from chessquito.piece import Couleur, Piece, Type
from chessquito.position import Coordonnees

C = lambda position: Coordonnees.creer_par_notation(position)
B2: Coordonnees = C('b2')

class GenererCoupsPossiblesViergeTestCase(unittest.TestCase):
    def setUp(self):
        self.echiquier = Echiquier.creer_vierge()

    def placer_en_b2(self, type_de_piece: Type) -> Echiquier:
        return self.echiquier.placer(Piece(type_de_piece, Couleur.NOIR), B2)

    def test_pion(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.PION)
        self.assertEqual(
                { C(x) for x in ('b1', 'b3') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

    def test_cavalier(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.CAVALIER)
        self.assertEqual(
                { C(x) for x in ('a4', 'c4', 'd3', 'd1') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

    def test_fou(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.FOU)
        self.assertEqual(
                { C(x) for x in ('a1', 'c3', 'd4', 'a3', 'c1') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

    def test_tour(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.TOUR)
        self.assertEqual(
                { C(x) for x in ('b1', 'b3', 'b4', 'a2', 'c2', 'd2') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

    def test_dame(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.DAME)
        self.assertEqual(
                { C(x) for x in ('a1', 'c3', 'd4', 'a3', 'c1', 'b1',
                                 'b3', 'b4', 'a2', 'c2', 'd2') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

    def test_roi(self):
        self.nouveauEchiquier = self.placer_en_b2(Type.ROI)
        self.assertEqual(
                { C(x) for x in ('b1', 'b3', 'a2', 'c2', 'a3', 'c3',
                                 'a1', 'c1') },
                set(self.nouveauEchiquier.generer_coups_possibles(B2)))

class GenererCoupsPossiblesNonViergeTestCase(unittest.TestCase):
    def setUp(self) :
        echiquier = Echiquier.creer_vierge()
        echiquier1 = echiquier.placer(Piece(Type.PION, Couleur.NOIR), C('b2'))
        echiquier2 = echiquier1.placer(Piece(Type.CAVALIER, Couleur.BLANC), C('d3'))
        echiquier3 = echiquier2.placer(Piece(Type.FOU, Couleur.NOIR), C('c4'))
        echiquier4 = echiquier3.placer(Piece(Type.TOUR, Couleur.BLANC), C('b3'))
        echiquier5 = echiquier4.placer(Piece(Type.DAME, Couleur.NOIR), C('b4'))
        self.nouveauEchiquier = echiquier5.placer(Piece(Type.ROI, Couleur.BLANC), C('c1'))

    def test_pion(self):
        self.assertEqual(
                { C(x) for x in ('b1', 'c1') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('b2'))))

    def test_cavalier(self):
        self.assertEqual(
                { C(x) for x in ('b2', 'b4') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('d3'))))

    def test_fou(self):
        self.assertEqual(
                { C(x) for x in ('b3', 'd3') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('c4'))))

    def test_tour(self):
        self.assertEqual(
                { C(x) for x in ('a3', 'c3', 'b2', 'b4') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('b3'))))

    def test_dame(self):
        self.assertEqual(
                { C(x) for x in ('a3', 'a4', 'b3', 'c3', 'd2') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('b4'))))

    def test_roi(self):
        self.assertEqual(
                { C(x) for x in ('b1', 'b2', 'c2', 'd1') },
                set(self.nouveauEchiquier.generer_coups_possibles(C('c1'))))
        echiquierAvecMenace = self.nouveauEchiquier.placer(
                Piece(Type.TOUR, Couleur.NOIR), C('a1'))
        echiquierAvecMenace = echiquierAvecMenace.placer(
                Piece(Type.TOUR, Couleur.NOIR), C('c3'))
        self.assertEqual(
                { C(x) for x in ('b2', 'd2') },
                set(echiquierAvecMenace.generer_coups_possibles(C('c1'))))

class RoiEnEchecTestCase(unittest.TestCase):

    def test_roi_echec_mutuel(self):
        echiquier = Echiquier.creer_vierge()
        echiquier = echiquier.placer(
           Piece(Type.ROI, Couleur.NOIR), C('b2'))
        echiquier = echiquier.placer(
                Piece(Type.ROI, Couleur.BLANC), C('b3'))
        self.assertEqual(True, echiquier.roi_en_echec(Couleur.BLANC))
        self.assertEqual(True, echiquier.roi_en_echec(Couleur.NOIR))

    # TODO: compléter avec d'autres tests unitaires

class CalculNiveauMenaceTestCase(unittest.TestCase):

    def setUp(self):
        self.echiquier = Echiquier.creer_vierge()

    def test_quand_aucune_menace(self):
        #Ici, couleur choisie arbitrairement
        self.assertEqual(0, self.echiquier.calcule_niveau_menace((1,1), Couleur.NOIR))

    def test_quand_une_menace(self):
        echiquier1 = self.echiquier.placer(Piece(Type.TOUR, Couleur.NOIR), (1,1))
        self.nouveauEchiquier = echiquier1.placer(Piece(Type.PION, Couleur.BLANC), (1,2))
        #self.nouveauEchiquier.afficher()
        self.assertEqual(1, self.nouveauEchiquier.calcule_niveau_menace((1,2), Couleur.NOIR))

    def test_quand_plusieurs_menace(self):
        echiquier1 = self.echiquier.placer(Piece(Type.TOUR, Couleur.NOIR), (1,1))
        echiquier2 = echiquier1.placer(Piece(Type.PION, Couleur.BLANC), (1,2))
        self.nouveauEchiquier = echiquier2.placer(Piece(Type.DAME, Couleur.NOIR), (1,3))
        #self.nouveauEchiquier.afficher()
        self.assertEqual(2, self.nouveauEchiquier.calcule_niveau_menace((1,2), Couleur.NOIR))
