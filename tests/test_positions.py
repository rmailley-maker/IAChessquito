import unittest

from chessquito.position import Colonne, Coordonnees, Traverse

class CoordonneesTestCase(unittest.TestCase):
    def test_eq(self):
        coordonnees = Coordonnees(Colonne(1), Traverse(1))
        self.assertEqual('b3', repr(coordonnees))
        self.assertEqual(coordonnees, (1, 1))
