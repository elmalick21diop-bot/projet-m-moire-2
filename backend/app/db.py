"""Stockage des parcelles : Postgres si DATABASE_URL est définie, sinon SQLite."""

import os
import tempfile
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

from sqlalchemy import (
    Column,
    Engine,
    Float,
    Index,
    Integer,
    MetaData,
    NullPool,
    String,
    Table,
    create_engine,
    func,
    insert,
    inspect,
    select,
    text,
)
from sqlalchemy.exc import IntegrityError

from .data import PARCELLES_INITIALES
from .schemas import Parcelle, ParcelleCreation

CHEMIN_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "agrismart.db"

metadata = MetaData()
parcelles = Table(
    "parcelles",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("nom", String, nullable=False),
    Column("culture", String, nullable=False),
    Column("niveau", String, nullable=False, server_default="succes"),
    Column("carte_x", Float, nullable=False),
    Column("carte_y", Float, nullable=False),
    Column("cree_le", String),  # date ISO ; NULL pour les parcelles de démonstration
    sqlite_autoincrement=True,
)
Index("parcelles_nom_unique", func.lower(parcelles.c.nom), unique=True)

# Demandes envoyées depuis le formulaire de contact du site vitrine
contacts = Table(
    "contacts",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("nom", String, nullable=False),
    Column("tel", String, nullable=False),
    Column("type", String, nullable=False),
    Column("message", String, nullable=False, server_default=""),
    Column("recu_le", String, nullable=False),  # date et heure ISO (UTC)
    sqlite_autoincrement=True,
)

COLONNES = (
    parcelles.c.id,
    parcelles.c.nom,
    parcelles.c.culture,
    parcelles.c.niveau,
    parcelles.c.carte_x,
    parcelles.c.carte_y,
)


def est_heberge() -> bool:
    return any(os.getenv(nom) for nom in ("VERCEL", "FASTAPICLOUD_DEPLOYMENT_ID"))


def est_durable() -> bool:
    """Faux si les modifications seraient perdues : SQLite chez un hébergeur."""
    return bool(os.getenv("DATABASE_URL")) or not est_heberge()


class NomDejaUtilise(Exception):
    pass


@lru_cache
def _creer_moteur(url: str) -> Engine:
    if url.startswith("sqlite"):
        return create_engine(url, poolclass=NullPool)
    # Les hébergeurs donnent postgres:// ou postgresql:// ; SQLAlchemy veut le pilote.
    url = "postgresql+psycopg://" + url.split("://", 1)[1]
    return create_engine(
        url,
        pool_size=2,
        pool_pre_ping=True,
        # Les requêtes préparées ne passent pas toujours à travers un pool de connexions.
        connect_args={"prepare_threshold": None, "connect_timeout": 8},
    )


def moteur() -> Engine:
    if url := os.getenv("DATABASE_URL"):
        return _creer_moteur(url)
    if est_heberge():
        # Démonstration en lecture seule : auth.py refuse la connexion sans DATABASE_URL.
        return _creer_moteur(f"sqlite:///{Path(tempfile.gettempdir(), 'agrismart.db').as_posix()}")
    return _creer_moteur(f"sqlite:///{os.getenv('AGRISMART_DB', CHEMIN_PAR_DEFAUT)}")


def initialiser() -> None:
    """Crée la table au premier lancement, avec les parcelles de démonstration."""
    with moteur().begin() as conn:
        if conn.dialect.name == "postgresql":
            # Deux instances peuvent démarrer en même temps.
            conn.execute(text("SELECT pg_advisory_xact_lock(727001)"))
        # Ajoutée après la première mise en ligne : créée aussi dans une base existante.
        contacts.create(conn, checkfirst=True)
        if inspect(conn).has_table("parcelles"):
            return
        metadata.create_all(conn)
        noms = ("nom", "culture", "niveau", "carte_x", "carte_y")
        conn.execute(insert(parcelles), [dict(zip(noms, p)) for p in PARCELLES_INITIALES])


def lister_parcelles() -> list[Parcelle]:
    with moteur().connect() as conn:
        lignes = conn.execute(select(*COLONNES).order_by(parcelles.c.id)).mappings()
        return [Parcelle(**ligne) for ligne in lignes]


def compter_ajouts_du_mois() -> int:
    mois = date.today().strftime("%Y-%m")
    requete = select(func.count()).where(func.substr(parcelles.c.cree_le, 1, 7) == mois)
    with moteur().connect() as conn:
        return conn.execute(requete).scalar_one()


def creer_parcelle(p: ParcelleCreation) -> Parcelle:
    requete = (
        insert(parcelles)
        .values(**p.model_dump(), cree_le=date.today().isoformat())
        .returning(*COLONNES)
    )
    try:
        with moteur().begin() as conn:
            return Parcelle(**conn.execute(requete).mappings().one())
    except IntegrityError as erreur:
        raise NomDejaUtilise(p.nom) from erreur


def modifier_parcelle(parcelle_id: int, p: ParcelleCreation) -> Parcelle | None:
    """Renvoie la parcelle modifiée, ou None si elle n'existe pas."""
    requete = (
        parcelles.update()
        .where(parcelles.c.id == parcelle_id)
        .values(**p.model_dump())
        .returning(*COLONNES)
    )
    try:
        with moteur().begin() as conn:
            ligne = conn.execute(requete).mappings().one_or_none()
    except IntegrityError as erreur:
        raise NomDejaUtilise(p.nom) from erreur
    return Parcelle(**ligne) if ligne else None


def supprimer_parcelle(parcelle_id: int) -> bool:
    """Renvoie False si la parcelle n'existe pas."""
    with moteur().begin() as conn:
        return conn.execute(parcelles.delete().where(parcelles.c.id == parcelle_id)).rowcount > 0


def enregistrer_contact(nom: str, tel: str, type_: str, message: str) -> int:
    recu_le = datetime.now(timezone.utc).isoformat(timespec="seconds")
    requete = (
        insert(contacts)
        .values(nom=nom, tel=tel, type=type_, message=message, recu_le=recu_le)
        .returning(contacts.c.id)
    )
    with moteur().begin() as conn:
        return conn.execute(requete).scalar_one()


def lister_contacts() -> list[dict]:
    with moteur().connect() as conn:
        lignes = conn.execute(select(contacts).order_by(contacts.c.id.desc())).mappings()
        return [dict(ligne) for ligne in lignes]
