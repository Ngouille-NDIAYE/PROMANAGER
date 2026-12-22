import sqlite3
from pathlib import Path


FICHIER = Path(__file__).resolve().parent.parent / "promanager.sqlite3"


def ouvrir(chemin=FICHIER):
    db = sqlite3.connect(chemin, isolation_level="DEFERRED")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialiser(db):
    with db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS utilisateur (
                id INTEGER PRIMARY KEY,
                nom TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS demande (
                id INTEGER PRIMARY KEY,
                titre TEXT NOT NULL,
                priorite TEXT NOT NULL,
                statut TEXT NOT NULL,
                demandeur_id INTEGER NOT NULL
                    REFERENCES utilisateur(id),
                responsable_id INTEGER
                    REFERENCES utilisateur(id),
                cree_le TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.executemany("""
            INSERT INTO utilisateur VALUES (?, ?, ?)
            ON CONFLICT(id) DO NOTHING
        """, [
            (1, "Awa", "collaborateur"),
            (2, "Moussa", "responsable")
        ])