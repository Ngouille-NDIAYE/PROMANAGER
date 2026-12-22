from modeles import Utilisateur
from gestionnaire import Gestionnaire


def main():

    gestion = Gestionnaire()

    demandeur = Utilisateur(1, "Awa")

    responsable = Utilisateur(
        2,
        "Moussa",
        "responsable"
    )

    while True:

        print("\n===== PROMANAGER V1 =====")
        print("1. Créer une demande")
        print("2. Lister les demandes")
        print("3. Rechercher une demande")
        print("4. Affecter une demande")
        print("5. Clôturer une demande")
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

                demande = gestion.obtenir(identifiant)

                print(demande)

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

            else:
                print("Choix invalide")

        except ValueError as erreur:
            print(f"Erreur : {erreur}")


if __name__ == "__main__":
    main()