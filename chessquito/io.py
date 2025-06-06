'''
Module pour les opérations d'entrée/sortie sur les descripteurs de fichier
standards, entre le code et l'utilisateur du programme.
'''

import enum
import typing
import sys

from .position import Coordonnees

IntEnumOuCoordonnees = typing.TypeVar(
        'IntEnumOuCoordonnees',
        enum.IntEnum,
        Coordonnees)

def lire_choix_utilisateur(
        message: str,
        type_de_choix: type[IntEnumOuCoordonnees]) -> IntEnumOuCoordonnees:
    """Demande à l'utilisateur de faire un choix sur l'entrée standard.

    Cette fonction crée une liste de choix possibles à partir d'une énumération
    entière ou d'une Coordonnees et demande à l'utilisateur de saisir une
    entrée permettant de construire une des valeurs d'un de ces types.

    La fonction est bloquante et questionne l'utilisateur tant que celui-ci
    n'a pas tapé une entrée constructible, envoyé un caractère
    de fin de fichier ou un signal d'interruption clavier.
    """
    match type_de_choix:
        case intEnum if issubclass(intEnum, enum.IntEnum):
            liste_choix = ' / '.join([f"{x.name} = {x.value}"
                                      for x in type_de_choix])
            def construire_choix(choix_str):
                try:
                    choix_entier = int(choix_str)
                except ValueError:
                    print("Erreur: la valeur entrée n'est pas entière.")
                    return None
                return type_de_choix(choix_entier)
        case coordonnees if coordonnees is Coordonnees:
            liste_choix = 'ex: a1, b3, d2, ...'
            def construire_choix(choix_str):
                choix_coordonnees= choix_str.replace(" ", "").lower()
                if len(choix_coordonnees) != 2:
                    print("Erreur: nombre de caractères différent de 2.")
                    return None
                return Coordonnees.creer_par_notation(choix_coordonnees)
        case _:
            raise NotImplementedError('Erreur: impossible de lire '
                                      'ce type de choix.')
    choix = None
    while choix is None:
        try:
            print(f"{message} ({liste_choix}): ", end='')
            choix_str = input()
            choix = construire_choix(choix_str)
        except ValueError:
            print('Erreur: la valeur entrée ne fait pas partie '
                  'des choix possibles.')
        except EOFError:
            print('\nCaractère de fin de fichier lu.'
                  "Fin d'exécution du programme.")
            sys.exit(0)
        except KeyboardInterrupt:
            print("\nSignal d'interruption reçu."
                  "Fin d'exécution du programme.")
            sys.exit(0)
    return choix
