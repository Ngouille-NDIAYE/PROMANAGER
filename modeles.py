from dataclasses import dataclass


@dataclass(frozen=True)
class Utilisateur:
    id: int
    nom: str
    role: str = "collaborateur"

    def __post_init__(self):
        if self.id <= 0 or not self.nom.strip():
            raise ValueError("Utilisateur invalide")

        if self.role not in ("collaborateur", "responsable"):
            raise ValueError("Rôle invalide")


class Demande:
    PRIORITES = ("Basse", "Normale", "Haute")

    def __init__(self, identifiant, titre, demandeur,
                 priorite="Normale"):

        if identifiant <= 0 or len(titre.strip()) < 5:
            raise ValueError("Identifiant ou titre invalide")

        self.id = identifiant
        self.titre = titre.strip()
        self.demandeur = demandeur
        self.priorite = priorite
        self._statut = "Nouvelle"
        self._responsable = None

    @property
    def priorite(self):
        return self._priorite

    @priorite.setter
    def priorite(self, valeur):
        valeur = valeur.strip().capitalize()

        if valeur not in self.PRIORITES:
            raise ValueError("Priorité invalide")

        self._priorite = valeur

    @property
    def statut(self):
        return self._statut

    @property
    def responsable(self):
        return self._responsable

    def affecter(self, utilisateur):
        if self.statut == "Clôturée":
            raise ValueError("Demande déjà clôturée")

        if utilisateur.role != "responsable":
            raise ValueError(
                "Le destinataire doit être responsable"
            )

        self._responsable = utilisateur
        self._statut = "En cours"

    def cloturer(self):
        if self.statut != "En cours":
            raise ValueError(
                "Seule une demande en cours est clôturable"
            )

        self._statut = "Clôturée"

    def __str__(self):
        nom = (
            self.responsable.nom
            if self.responsable
            else "Aucun"
        )

        return (
            f"#{self.id} {self.titre} [{self.priorite}] "
            f"{self.statut} / Responsable : {nom}"
        )