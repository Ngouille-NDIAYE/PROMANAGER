from contextlib import closing

from .base import ouvrir, initialiser
from .depot import DepotDemandes


def menu(gestion):

    demandeur = gestion.utilisateur(1)
    responsable = gestion.utilisateur(2)

    while True:

        print("\n===== PROMANAGER V2 - SQLITE =====")
        print("1. Créer une demande")
        print("2. Lister les demandes")
        print("3. Rechercher une demande")
        print("4. Affecter une demande")
        print("5. Clôturer une demande")
        print("6. Supprimer une demande")
        print("0. Quitter")

        choix = input("Votre choix : ").strip()

        try:

            if choix == "0":
                print("Au revoir !")
                break

            elif choix == "1":

                titre = input("Titre : ")
                priorite = input(
                    "Priorité (Basse, Normale, Haute) : "
                )

                demande = gestion.creer(
                    titre,
                    demandeur,
                    priorite
                )

                print("Demande créée avec succès !")
                print(demande)

            elif choix == "2":

                demandes = gestion.lister()

                if not demandes:
                    print("Aucune demande")
                else:
                    for demande in demandes:
                        print(demande)

            elif choix == "3":

                identifiant = int(
                    input("Identifiant : ")
                )

                print(gestion.obtenir(identifiant))

            elif choix == "4":

                identifiant = int(
                    input("Identifiant : ")
                )

                gestion.affecter(
                    identifiant,
                    responsable
                )

                print("Affectation effectuée")

            elif choix == "5":

                identifiant = int(
                    input("Identifiant : ")
                )

                gestion.cloturer(identifiant)

                print("Clôture effectuée")

            elif choix == "6":

                identifiant = int(
                    input("Identifiant : ")
                )

                confirmation = input(
                    "Confirmer la suppression (oui/non) : "
                ).strip().lower()

                if confirmation == "oui":
                    gestion.supprimer(identifiant)
                    print("Demande supprimée")
                else:
                    print("Suppression annulée")

            else:
                print("Choix invalide")

        except ValueError as erreur:
            print(f"Erreur : {erreur}")


def main():

    with closing(ouvrir()) as db:
        initialiser(db)
        menu(DepotDemandes(db))


if __name__ == "__main__":
    main()