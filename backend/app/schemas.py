"""Modèles de réponse de l'API AgriSmart."""

from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Texte = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Pourcentage = Annotated[float, Field(ge=0, le=100)]


class Niveau(str, Enum):
    """Niveau d'importance ; le frontend en déduit la couleur."""

    succes = "succes"
    info = "info"
    alerte = "alerte"
    danger = "danger"


class TypeMois(str, Enum):
    culture = "culture"
    repos = "repos"


class MotDePasse(BaseModel):
    mot_de_passe: str = Field(max_length=200)


class Jeton(BaseModel):
    jeton: str


class Session(BaseModel):
    connexion_requise: bool
    connecte: bool


class Exploitation(BaseModel):
    ville: str
    pays: str
    saison: str
    annee: int


class Utilisateur(BaseModel):
    nom: str
    role: str
    initiales: str


class Stat(BaseModel):
    icone: str
    valeur: str
    libelle: str
    niveau: Niveau
    tendance: str
    tendance_positive: bool


class Agent(BaseModel):
    id: str
    nom: str
    icone: str
    statut: str
    niveau: Niveau


class ParcelleCreation(BaseModel):
    nom: Texte
    culture: Texte
    # Position sur la carte schématique, en pourcentage.
    carte_x: Pourcentage
    carte_y: Pourcentage


class Parcelle(ParcelleCreation):
    id: int
    niveau: Niveau


class Prevision(BaseModel):
    jour: str
    icone: str
    temperature: int


class Meteo(BaseModel):
    icone: str
    description: str
    temperature: int
    humidite: int
    vent_kmh: int
    pluie_mm: int
    uv_index: int
    uv_libelle: str
    previsions: list[Prevision]


class Alerte(BaseModel):
    id: int
    titre: str
    description: str
    niveau: Niveau
    anciennete: str


class Mois(BaseModel):
    nom: str
    type: TypeMois | None = None
    actif: bool = False


class Phase(BaseModel):
    nom: str
    icone: str
    periode: str
    pourcentage: int
    niveau: Niveau


class Calendrier(BaseModel):
    annee: int
    mois: list[Mois]
    phases: list[Phase]


class FacteurRisque(BaseModel):
    nom: str
    score: int
    niveau: Niveau


class Risques(BaseModel):
    score: int
    libelle: str
    niveau: Niveau
    facteurs: list[FacteurRisque]


class TemperatureJour(BaseModel):
    jour: str
    max: float
    min: float


class MesureSol(BaseModel):
    libelle: str
    valeur: str
    # Remplissage de la jauge, de 0 à 100.
    pourcentage: float
    niveau: Niveau


class Recommandation(BaseModel):
    id: int
    icone: str
    titre: str
    description: str
    etiquette: str
    niveau: Niveau


class Dashboard(BaseModel):
    exploitation: Exploitation
    utilisateur: Utilisateur
    stats: list[Stat]
    agents: list[Agent]
    parcelles: list[Parcelle]
    meteo: Meteo
    alertes: list[Alerte]
    calendrier: Calendrier
    risques: Risques
    temperatures: list[TemperatureJour]
    sol: list[MesureSol]
    recommandations: list[Recommandation]


class DemandeContact(BaseModel):
    """Formulaire de contact du site vitrine."""

    nom: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
    tel: Annotated[str, StringConstraints(strip_whitespace=True, min_length=6, max_length=30)]
    type: Literal["Producteur", "Coopérative", "ONG ou projet", "Autre"] = "Producteur"
    msg: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] = ""
