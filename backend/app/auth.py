"""Connexion par mot de passe unique (variable ADMIN_PASSWORD).

Sans ADMIN_PASSWORD, les modifications sont libres en local (base SQLite) et
refusées dès que l'application est hébergée.
"""

import hashlib
import hmac
import os
import time
from functools import lru_cache
from typing import Annotated

from fastapi import Header, HTTPException

from . import db

DUREE_SESSION = 7 * 24 * 3600  # même durée que le cookie du frontend
LONGUEUR_MINIMALE = 12


def connexion_requise() -> bool:
    return db.est_heberge() or any(os.getenv(nom) for nom in ("ADMIN_PASSWORD", "DATABASE_URL"))


def _mot_de_passe() -> str | None:
    """Le mot de passe configuré, ou None s'il est inutilisable ou la base non durable."""
    if not db.est_durable():
        return None
    valeur = os.getenv("ADMIN_PASSWORD", "")
    return valeur if len(valeur) >= LONGUEUR_MINIMALE else None


@lru_cache
def _cle(mot_de_passe: str) -> bytes:
    # Dérivée du mot de passe : le changer invalide toutes les sessions.
    return hashlib.scrypt(
        mot_de_passe.encode(), salt=b"agrismart-session", n=2**14, r=8, p=1
    )


def _signer(expiration: str, mot_de_passe: str) -> str:
    return hmac.new(_cle(mot_de_passe), expiration.encode(), hashlib.sha256).hexdigest()


def ouvrir_session(essai: str) -> str:
    attendu = _mot_de_passe()
    if attendu is None:
        raise HTTPException(503, "Connexion non configurée.")
    if not hmac.compare_digest(essai.encode(), attendu.encode()):
        raise HTTPException(401, "Mot de passe incorrect.")
    expiration = str(int(time.time()) + DUREE_SESSION)
    return f"{expiration}.{_signer(expiration, attendu)}"


def _jeton_valide(jeton: str) -> bool:
    attendu = _mot_de_passe()
    expiration, _, signature = jeton.partition(".")
    if attendu is None or not (expiration.isascii() and expiration.isdigit()):
        return False
    if not hmac.compare_digest(signature.encode(), _signer(expiration, attendu).encode()):
        return False
    return int(expiration) > time.time()


def est_connecte(authorization: Annotated[str | None, Header()] = None) -> bool:
    if not connexion_requise():
        return True
    schema, _, jeton = (authorization or "").partition(" ")
    return schema.lower() == "bearer" and _jeton_valide(jeton)


def exiger_connexion(authorization: Annotated[str | None, Header()] = None) -> None:
    if not est_connecte(authorization):
        raise HTTPException(401, "Connexion requise.")
