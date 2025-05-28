

class Tour():

    def __init__(self, appartientIA):
        self.appartientIA = appartientIA
    
    def __str__(self):
        return "~T~" if self.appartientIA else " T "

class Pion():
    def __init__(self, appartientIA):
        self.appartientIA = appartientIA
    
    def __str__(self):
        return "~P~" if self.appartientIA else " P "
    
class Jeu:
    
    def __init__ (self, version):
        self.version = version
        self.echiquier = [[' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],]
    
    def afficher(self):
        print("    0   1   2   3")
        print("  ----------------")
        for i in range(len(self.echiquier)):
            print(f"{i}|", end="")
            for j in self.echiquier[i]:
                print(f" {j}", end="")
            print()

    def caseValide(self, coordonnees):
        return ( self.echiquier[coordonnees[0]][coordonnees[1]] == ' . ' and coordonnees[0] >= 0 and coordonnees[1] < 4 )
    
    def jouer(self, piece, coordonnees):
        if(self.caseValide(coordonnees)):
            self.echiquier[coordonnees[0]][coordonnees[1]] = piece



    
jeu = Jeu(1)
jeu.afficher()

tour = Tour(False)
jeu.jouer(tour,[0,0])
jeu.jouer(Pion(True), [0,1])
jeu.afficher()
