from .modeles import Demande, Utilisateur


class DepotDemandes:

    def __init__(self, db):
        self.db = db

    def utilisateur(self, identifiant):
        ligne = self.db.execute(
            "SELECT id, nom, role FROM utilisateur WHERE id = ?",
            (identifiant,)
        ).fetchone()

        if ligne is None:
            raise ValueError("Utilisateur introuvable")

        return Utilisateur(*ligne)

    def creer(self, titre, demandeur, priorite="Normale"):
        if not isinstance(titre, str) or len(titre.strip()) < 5:
            raise ValueError("Titre invalide")

        if not isinstance(priorite, str):
            raise ValueError("Priorité invalide")

        priorite = priorite.strip().capitalize()

        if priorite not in Demande.PRIORITES:
            raise ValueError("Priorité invalide")

        with self.db:
            cur = self.db.execute("""
                INSERT INTO demande
                (titre, priorite, statut, demandeur_id)
                VALUES (?, ?, 'Nouvelle', ?)
            """, (
                titre.strip(),
                priorite,
                demandeur.id
            ))

            demande = Demande(
                cur.lastrowid,
                titre,
                demandeur,
                priorite
            )

        return demande

    def _objet(self, ligne):
        d = Demande(
            ligne["id"],
            ligne["titre"],
            self.utilisateur(ligne["demandeur_id"]),
            ligne["priorite"]
        )

        if ligne["responsable_id"] is not None:
            d.affecter(
                self.utilisateur(ligne["responsable_id"])
            )

        if ligne["statut"] == "Clôturée":
            d.cloturer()

        if d.statut != ligne["statut"]:
            raise ValueError("État enregistré incohérent")

        return d

    def obtenir(self, identifiant):
        ligne = self.db.execute(
            "SELECT * FROM demande WHERE id = ?",
            (identifiant,)
        ).fetchone()

        if ligne is None:
            raise ValueError("Demande introuvable")

        return self._objet(ligne)

    def lister(self):
        lignes = self.db.execute(
            "SELECT * FROM demande ORDER BY id"
        )

        return tuple(
            self._objet(ligne) for ligne in lignes
        )

    def affecter(self, identifiant, responsable):
        self.db.execute("BEGIN IMMEDIATE")

        try:
            d = self.obtenir(identifiant)
            d.affecter(responsable)

            self.db.execute("""
                UPDATE demande
                SET responsable_id = ?, statut = ?
                WHERE id = ?
            """, (
                responsable.id,
                d.statut,
                d.id
            ))

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def cloturer(self, identifiant):
        self.db.execute("BEGIN IMMEDIATE")

        try:
            d = self.obtenir(identifiant)
            d.cloturer()

            self.db.execute(
                "UPDATE demande SET statut = ? WHERE id = ?",
                (d.statut, d.id)
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def supprimer(self, identifiant):
        with self.db:
            cur = self.db.execute(
                "DELETE FROM demande WHERE id = ?",
                (identifiant,)
            )

            if cur.rowcount == 0:
                raise ValueError("Demande introuvable")

    def filtrer(self, priorite):
        lignes = self.db.execute(
            "SELECT * FROM demande WHERE priorite = ? ORDER BY id",
            (priorite.strip().capitalize(),)
        )

        return tuple(
            self._objet(ligne) for ligne in lignes
        )