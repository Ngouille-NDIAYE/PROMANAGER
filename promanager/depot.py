from .modeles import Demande, Utilisateur


class DepotDemandes:
    def __init__(self, db):
        self.db = db

    def utilisateur(self, identifiant):
        ligne = self.db.execute(
            "SELECT id, nom, role FROM utilisateur WHERE id = ?", (identifiant,)
        ).fetchone()
        if ligne is None:
            raise ValueError("Utilisateur introuvable")
        return Utilisateur(ligne["id"], ligne["nom"], ligne["role"])

    def _convertir(self, ligne):
        demande = Demande(
            ligne["id"], ligne["titre"],
            self.utilisateur(ligne["demandeur_id"]), ligne["priorite"]
        )
        statut = ligne["statut"]
        responsable_id = ligne["responsable_id"]
        if statut == "Nouvelle" and responsable_id is None:
            return demande
        if statut not in ("En cours", "Clôturée") or responsable_id is None:
            raise ValueError("État enregistré incohérent")
        try:
            demande.affecter(self.utilisateur(responsable_id))
            if statut == "Clôturée":
                demande.cloturer()
        except ValueError as exc:
            raise ValueError("État enregistré incohérent") from exc
        return demande

    def obtenir(self, identifiant):
        ligne = self.db.execute(
            "SELECT * FROM demande WHERE id = ?", (identifiant,)
        ).fetchone()
        if ligne is None:
            raise ValueError("Demande introuvable")
        return self._convertir(ligne)

    def lister(self):
        lignes = self.db.execute("SELECT * FROM demande ORDER BY id").fetchall()
        return [self._convertir(ligne) for ligne in lignes]

    def creer(self, titre, demandeur, priorite="Normale"):
        demande = Demande(1, titre, demandeur, priorite)
        with self.db:
            curseur = self.db.execute(
                "INSERT INTO demande (titre, priorite, statut, demandeur_id) "
                "VALUES (?, ?, ?, ?)",
                (demande.titre, demande.priorite, demande.statut, demandeur.id)
            )
        return self.obtenir(curseur.lastrowid)

    def affecter(self, identifiant, responsable):
        demande = self.obtenir(identifiant)
        demande.affecter(responsable)
        with self.db:
            self.db.execute(
                "UPDATE demande SET responsable_id = ?, statut = ? WHERE id = ?",
                (responsable.id, demande.statut, identifiant)
            )

    def cloturer(self, identifiant):
        demande = self.obtenir(identifiant)
        demande.cloturer()
        with self.db:
            self.db.execute(
                "UPDATE demande SET statut = ? WHERE id = ?",
                (demande.statut, identifiant)
            )

    def supprimer(self, identifiant):
        self.obtenir(identifiant)
        with self.db:
            self.db.execute("DELETE FROM demande WHERE id = ?", (identifiant,))
