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
    

    
    def __init__ (self, version, echiquier=echiquier_depart, nb_pieces = 0, nb_deplacements_sans_prise = 0, initialisationFinie = False, estTourIA = False):
        self.version = version
        self.echiquier = echiquier
        self.nb_pieces = nb_pieces
        self.nb_deplacements_sans_prise = nb_deplacements_sans_prise
        self.initialisationFinie = initialisationFinie
        self.estTourIA = estTourIA
    
    def afficher(self):
        print("    0   1   2   3")
        print("  ----------------")
        for i in range(len(self.echiquier)):
            print(f"{i}|", end="")
            for j in self.echiquier[i]:
                print(f" {j}", end="")
            print()

    def estCaseVide(self, coordonnees):
        return self.echiquier[coordonnees[0]][coordonnees[1]] == ' . '
    
    def coordonnesSontValides(self, coordonnees):
        return coordonnees[0] >= 0 and coordonnees[1] < 4

    
    
    def placer(self, piece, coordonnees):
        
        if(self.estCaseVide(coordonnees) and self.coordonnesSontValides(coordonnees)):
            nouveauJeu = Jeu(self.version, self.echiquier.copy(), self.nb_pieces, self.nb_deplacements_sans_prise, self.initialisationFinie, self.estTourIA)
            nouveauJeu.echiquier[coordonnees[0]][coordonnees[1]] = piece
            if(nouveauJeu.nb_pieces == 8):
                nouveauJeu.initialisationFinie = True
            return nouveauJeu
        else :
            print("Case occupée")
    
    def deplacer(self, coordonnees_debut, coordonnees_fin):
        # faire vérification sur la validité du mouvement selon la pièce déplacée
        if(not(self.estCaseVide(coordonnees_debut)) and self.coordonnesSontValides(coordonnees_debut) and self.coordonnesSontValides(coordonnees_fin)):
            nouveauJeu = Jeu(self.version, self.echiquier.copy(), self.nb_pieces, self.nb_deplacements_sans_prise, self.initialisationFinie, self.estTourIA)
            nouveauJeu.echiquier[coordonnees_fin[0]][coordonnees_fin[1]] = nouveauJeu.echiquier[coordonnees_debut[0]][coordonnees_debut[1]]
            nouveauJeu.echiquier[coordonnees_debut[0]][coordonnees_fin[1]] = ' . '
            return nouveauJeu
        else : 
            print("case non valide")
    
    def coupsPossibles(self):
        if(self.estFini()):
            return []
        else:
            resultat = []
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
    
    
    def estFini(self):
        return self.initialisationFinie and (self.nb_deplacements_sans_prise == 5 or self.nb_pieces == 0)
        
def gagner(jeu):
    """ A COMPLETER """
    return 3

def valMax( jeu, alpha, beta ) :
     
    # si c'est un état terminal
    # on retourne le meilleur score obtenu
    score = gagner(jeu)
    if score != 0 :
        return score, 'f'

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0,'f'

    scoreMax = -2
    coupMax = -1 # i.e. Nimp
    for coup in lesCoups : 
        coordDebut, coordFin = coup
        if(jeu.initialisationFinie):   
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else: 
            prochainJeu = jeu.placer(coordFin)
        score, _  = valMin(prochainJeu,alpha,beta)
        if score > scoreMax :
            scoreMax = score
            coupMax = coup
        alpha = max(alpha, scoreMax)
        if beta <= alpha :
            break
    return scoreMax, coupMax

def valMin( jeu, alpha, beta ) :
    score = gagner(jeu)
    if score != 0 :
        return score, 'f'

    lesCoups = jeu.coupsPossibles()
    # Ou bien il n'y a plus de lesCoups à jouer
    if len(lesCoups)==0 :
        return 0,'f'

    coupMin = -1 
    for coup in lesCoups :    
        coordDebut, coordFin = coup
        if(jeu.initialisationFinie):   
            prochainJeu = jeu.deplacer(coordDebut, coordFin)
        else: 
            prochainJeu = jeu.placer(coordFin)
        score,_= valMax(prochainJeu,alpha,beta)
        if score < scoreMin :
            scoreMin = score
            coupMin = coup
        beta = min(beta, scoreMin)
        if beta <= alpha :
            break
    return scoreMin, coupMin
    
jeu = Jeu(1)
jeu.afficher()

tour = Tour(False)
nouveauJeu1 = jeu.placer(tour,(0,0))
nouveauJeu2 = nouveauJeu1.placer(Pion(True), (0,1))
nouveauJeu2.afficher()
