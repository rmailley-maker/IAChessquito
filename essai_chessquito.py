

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

    echiquier_depart = [[' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],
                           [' . ', ' . ', ' . ', ' . '],]
    
    def __init__ (self, version, echiquier=echiquier_depart):
        self.version = version
        self.echiquier = echiquier
    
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
            nouveauJeu = Jeu(self.version, self.echiquier.copy())
            nouveauJeu.echiquier[coordonnees[0]][coordonnees[1]] = piece
            return nouveauJeu
        else :
            print("Case occupée")
        


    
jeu = Jeu(1)
jeu.afficher()

tour = Tour(False)
nouveauJeu1 = jeu.jouer(tour,[0,0])
nouveauJeu2 = nouveauJeu1.jouer(Pion(True), [0,1])
nouveauJeu2.afficher()
