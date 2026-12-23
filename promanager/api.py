from contextlib import closing
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from .base import ouvrir, initialiser
from .depot import DepotDemandes


# =====================================================
# CONFIGURATION DE L'APPLICATION
# =====================================================

app = FastAPI(
    title="PROMANAGER",
    description="Application de gestion des demandes avec FastAPI et SQLite",
    version="3.0"
)


# =====================================================
# INITIALISATION DE LA BASE DE DONNEES
# =====================================================

def preparer_base():
    with closing(ouvrir()) as db:
        initialiser(db)


preparer_base()


# =====================================================
# VERIFICATION DU SERVEUR
# =====================================================

@app.get("/sante")
def sante():
    return {
        "service": "PROMANAGER",
        "version": "3.0",
        "ok": True
    }


# =====================================================
# MODELE DE CREATION D'UNE DEMANDE
# =====================================================

class Creation(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    titre: str = Field(
        min_length=5,
        max_length=120
    )

    demandeur_id: int = Field(
        gt=0,
        strict=True
    )

    priorite: Literal[
        "Basse",
        "Normale",
        "Haute"
    ] = "Normale"


# =====================================================
# MODELE D'AFFECTATION
# =====================================================

class Affectation(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    responsable_id: int = Field(
        gt=0,
        strict=True
    )


# =====================================================
# MODELE DE LECTURE
# =====================================================

class Lecture(BaseModel):

    id: int
    titre: str
    priorite: str
    statut: str
    demandeur: str
    responsable: str | None


# =====================================================
# CONVERSION DES OBJETS EN REPONSES JSON
# =====================================================

def vue(d):

    return Lecture(
        id=d.id,
        titre=d.titre,
        priorite=d.priorite,
        statut=d.statut,
        demandeur=d.demandeur.nom,
        responsable=(
            d.responsable.nom
            if d.responsable
            else None
        )
    )


# =====================================================
# GESTION DES ERREURS
# =====================================================

def erreur(exc):

    message = str(exc)

    if message in (
        "Demande introuvable",
        "Utilisateur introuvable"
    ):
        return HTTPException(
            status_code=404,
            detail=message
        )

    if message == "État enregistré incohérent":
        return HTTPException(
            status_code=500,
            detail="Données incohérentes"
        )

    return HTTPException(
        status_code=409,
        detail=message
    )


# =====================================================
# LISTER LES DEMANDES
# =====================================================

@app.get("/demandes")
def lister() -> list[Lecture]:

    with closing(ouvrir()) as db:

        depot = DepotDemandes(db)

        demandes = depot.lister()

        return [vue(d) for d in demandes]


# =====================================================
# CONSULTER UNE DEMANDE
# =====================================================

@app.get("/demandes/{numero}")
def consulter(numero: int) -> Lecture:

    with closing(ouvrir()) as db:

        depot = DepotDemandes(db)

        try:
            demande = depot.obtenir(numero)

            return vue(demande)

        except ValueError as exc:
            raise erreur(exc) from exc


# =====================================================
# CREER UNE DEMANDE
# ===