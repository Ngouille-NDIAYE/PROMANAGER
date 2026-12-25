from contextlib import closing

from .base import ouvrir, initialiser
from .depot import DepotDemandes


def main():
    with closing(ouvrir()) as db:
        initialiser(db)
        depot = DepotDemandes(db)
        while True:
            print("\n1. Lister les demandes")
            print("2. Créer une demande")
            print("3. Affecter une demande")
            print("4. Clôturer une demande")
            print("0. Quitter")
            choix = input("Choix : ").strip()
            try:
                if choix == "0":
                    return
                if choix == "1":
                    demandes = depot.lister()
                    print("\n".join(map(str, demandes)) or "Aucune demande.")
                elif choix == "2":
                    titre = input("Titre : ")
                    auteur = depot.utilisateur(int(input("Identifiant du demandeur : ")))
                    priorite = input("Priorité (Basse/Normale/Haute) [Normale] : ").strip() or "Normale"
                    print(depot.creer(titre, auteur, priorite))
                elif choix == "3":
                    numero = int(input("Numéro de demande : "))
                    responsable = depot.utilisateur(int(input("Identifiant du responsable : ")))
                    depot.affecter(numero, responsable)
                    print(depot.obtenir(numero))
                elif choix == "4":
                    numero = int(input("Numéro de demande : "))
                    depot.cloturer(numero)
                    print(depot.obtenir(numero))
                else:
                    print("Choix inconnu.")
            except ValueError as exc:
                print("Erreur :", exc)


if __name__ == "__main__":
    main()
