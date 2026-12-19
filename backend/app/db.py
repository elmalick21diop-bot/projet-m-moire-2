"""Stockage des parcelles dans SQLite."""

import os
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from .data import PARCELLES_INITIALES
from .schemas import Parcelle, ParcelleCreation

CHEMIN_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "agrismart.db"


class NomDejaUtilise(Exception):
    pass


def connexion() -> sqlite3.Connection:
    conn = sqlite3.connect(os.getenv("AGRISMART_DB", CHEMIN_PAR_DEFAUT))
    conn.row_factory = sqlite3.Row
    return conn


def initialiser() -> None:
    """Crée la table au premier lancement, avec les parcelles de démonstration."""
    with closing(connexion()) as conn, conn:
        existe = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'parcelles'"
        ).fetchone()
        if existe:
            return
        conn.execute(
            """
            CREATE TABLE parcelles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE COLLATE NOCASE,
                culture TEXT NOT NULL,
                niveau TEXT NOT NULL DEFAULT 'succes',
                carte_x REAL NOT NULL,
                carte_y REAL NOT NULL,
                cree_le TEXT  -- date ISO ; NULL pour les parcelles de démonstration
            )
            """
        )
        conn.executemany(
            "INSERT INTO parcelles (nom, culture, niveau, carte_x, carte_y) VALUES (?, ?, ?, ?, ?)",
            PARCELLES_INITIALES,
        )


def lister_parcelles() -> list[Parcelle]:
    with closing(connexion()) as conn:
        lignes = conn.execute(
            "SELECT id, nom, culture, niveau, carte_x, carte_y FROM parcelles ORDER BY id"
        )
        return [Parcelle(**dict(ligne)) for ligne in lignes]


def compter_ajouts_du_mois() -> int:
    mois = date.today().strftime("%Y-%m")
    with closing(connexion()) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM parcelles WHERE substr(cree_le, 1, 7) = ?", (mois,)
        ).fetchone()[0]


def creer_parcelle(p: ParcelleCreation) -> Parcelle:
    with closing(connexion()) as conn, conn:
        try:
            ligne = conn.execute(
                """
                INSERT INTO parcelles (nom, culture, carte_x, carte_y, cree_le)
                VALUES (?, ?, ?, ?, ?)
                RETURNING id, nom, culture, niveau, carte_x, carte_y
                """,
                (p.nom, p.culture, p.carte_x, p.carte_y, date.today().isoformat()),
            ).fetchone()
        except sqlite3.IntegrityError as erreur:
            raise NomDejaUtilise(p.nom) from erreur
        return Parcelle(**dict(ligne))


def modifier_parcelle(parcelle_id: int, p: ParcelleCreation) -> Parcelle | None:
    """Renvoie la parcelle modifiée, ou None si elle n'existe pas."""
    with closing(connexion()) as conn, conn:
        try:
            ligne = conn.execute(
                """
                UPDATE parcelles SET nom = ?, culture = ?, carte_x = ?, carte_y = ?
                WHERE id = ?
                RETURNING id, nom, culture, niveau, carte_x, carte_y
                """,
                (p.nom, p.culture, p.carte_x, p.carte_y, parcelle_id),
            ).fetchone()
        except sqlite3.IntegrityError as erreur:
            raise NomDejaUtilise(p.nom) from erreur
        return Parcelle(**dict(ligne)) if ligne else None


def supprimer_parcelle(parcelle_id: int) -> bool:
    """Renvoie False si la parcelle n'existe pas."""
    with closing(connexion()) as conn, conn:
        return conn.execute("DELETE FROM parcelles WHERE id = ?", (parcelle_id,)).rowcount > 0
