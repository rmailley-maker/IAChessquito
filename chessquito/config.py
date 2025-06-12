'''
Module contenant des variables globales de configuration du projet.
'''

# Si vrai(par défaut), utilisation de la plage unicode U+1FA00–U+1FA6F pour
# afficher les pièces dans l'échiquier.
# Si faux, utilisation de la première lettre de chaque pièce, suivie
# de la première lettre indiquant la couleur de la pièce pour l'affichage
# des pièces dans l'échiquier.
# Ce paramètre peut être désactivé par l'utilisation du paramètre de commande
# "--sans-unicode" lors de l'exécution du script principal ou par l'appel
# de la méthode de classe Piece.definir_utiliser_symboles_de_pieces_unicode.
UTILISER_SYMBOLES_DE_PIECES_UNICODE: bool = True
DIMENSIONS_PLATEAU: int = 4
TEMPS_LIMITE_NIVEAU: int = 3
TEMPS_LIMITE_MAX: int = 10
PROFONDEUR_ALPHA_BETA_MAX: int = 20
