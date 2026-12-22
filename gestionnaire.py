from modeles import Demande


class Gestionnaire:

    def __init__(self):
        self._demandes = {}
        self._prochain_id = 1

    def creer(self, titre, demandeur, priorite="Normale"):

        demande = Demande(
            self._prochain_id,
            titre,
            demandeur,
            priorite
        )

        self._demandes[demande.id] = demande
        self._prochain_id += 1

        return demande

    def obtenir(self, identifiant):

        if identifiant not in self._demandes:
            raise ValueError("Demande introuvable")

        return self._demandes[identifiant]

    def lister(self):
        return tuple(self._demandes.values())

    def filtrer(self, priorite):

        return tuple(
            d for d in self.lister()
            if d.priorite == priorite
        )

    def affecter(self, identifiant, responsable):

        self.obtenir(identifiant).affecter(responsable)

    def cloturer(self, identifiant):

        self.obtenir(identifiant).cloturer()