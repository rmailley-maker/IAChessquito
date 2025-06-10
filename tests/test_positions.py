import unittest

from chessquito.position import Colonne, Coordonnees, Traverse

class CoordonneesTestCase(unittest.TestCase):
    def test_eq(self):
        b3 = Coordonnees(Colonne(1), Traverse(1))
        self.assertEqual('b3', repr(b3))
        c1 = Coordonnees(Colonne(2), Traverse(3))
        self.assertEqual('c1', repr(c1))
        self.assertEqual(c1, (3, 2))
