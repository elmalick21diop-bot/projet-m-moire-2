"""Données de démonstration, reprises de la maquette HTML d'origine.

À remplacer par une base de données et de vraies sources (capteurs, météo, agents IA).
"""

from .schemas import (
    Agent,
    Alerte,
    Calendrier,
    Exploitation,
    FacteurRisque,
    MesureSol,
    Meteo,
    Mois,
    Niveau,
    Phase,
    Prevision,
    Recommandation,
    Risques,
    Stat,
    TemperatureJour,
    TypeMois,
    Utilisateur,
)

EXPLOITATION = Exploitation(ville="Kaolack", pays="Sénégal", saison="Hivernage", annee=2025)
UTILISATEUR = Utilisateur(nom="El Hadji Malick Diop", role="Porteur du Projet", initiales="MD")

AGENTS = [
    Agent(id="risques", nom="Risques", icone="🔴", statut="Score: 6/10", niveau=Niveau.alerte),
    Agent(id="culture", nom="Culture", icone="🟢", statut="Semis recommandé", niveau=Niveau.succes),
    Agent(id="sol", nom="Sol", icone="🟤", statut="pH optimal", niveau=Niveau.succes),
    Agent(id="temperature", nom="Température", icone="🌡️", statut="32°C — Normal", niveau=Niveau.succes),
    Agent(id="meteo", nom="Météo", icone="🌧️", statut="Pluie +48h", niveau=Niveau.alerte),
]

# Insérées dans la base à sa création : nom, culture, niveau, carte_x, carte_y.
PARCELLES_INITIALES = [
    ("Parcelle A", "Mil", "succes", 44, 38),
    ("Parcelle B", "Arachide", "alerte", 38, 52),
    ("Parcelle C", "Sorgho", "succes", 55, 30),
    ("Parcelle D", "Maraîchage", "danger", 52, 60),
]

METEO = Meteo(
    icone="⛅",
    description="Partiellement nuageux",
    temperature=32,
    humidite=78,
    vent_kmh=14,
    pluie_mm=12,
    uv_index=8,
    uv_libelle="Élevé",
    previsions=[
        Prevision(jour="Mer", icone="⛅", temperature=34),
        Prevision(jour="Jeu", icone="🌧️", temperature=29),
        Prevision(jour="Ven", icone="🌩️", temperature=27),
        Prevision(jour="Sam", icone="🌤️", temperature=31),
        Prevision(jour="Dim", icone="☀️", temperature=35),
    ],
)

ALERTES = [
    Alerte(
        id=1,
        titre="Risque d'inondation — Parcelle D",
        description="Agent Météo : précipitations >80mm prévues vendredi",
        niveau=Niveau.danger,
        anciennete="12 min",
    ),
    Alerte(
        id=2,
        titre="Striga détecté — Parcelle B",
        description="Agent Risques : plante parasite identifiée (87%)",
        niveau=Niveau.alerte,
        anciennete="1h",
    ),
    Alerte(
        id=3,
        titre="Sol acide — Parcelle A",
        description="Agent Sol : pH 5.1, amendement recommandé",
        niveau=Niveau.alerte,
        anciennete="3h",
    ),
    Alerte(
        id=4,
        titre="Fenêtre de semis optimale",
        description="Agent Culture : semis mil Parcelle C d'ici 72h",
        niveau=Niveau.succes,
        anciennete="6h",
    ),
]

CALENDRIER = Calendrier(
    annee=2025,
    mois=[
        Mois(nom="Jan"),
        Mois(nom="Fév"),
        Mois(nom="Mar"),
        Mois(nom="Avr", type=TypeMois.repos),
        Mois(nom="Mai", type=TypeMois.repos),
        Mois(nom="Jun", type=TypeMois.culture),
        Mois(nom="Jul", type=TypeMois.culture, actif=True),
        Mois(nom="Aoû", type=TypeMois.culture),
        Mois(nom="Sep", type=TypeMois.culture),
        Mois(nom="Oct"),
        Mois(nom="Nov"),
        Mois(nom="Déc"),
    ],
    phases=[
        Phase(nom="Culture", icone="🟢", periode="Juin–Sep", pourcentage=60, niveau=Niveau.succes),
        Phase(nom="Repos sol", icone="🟡", periode="Avr–Mai", pourcentage=30, niveau=Niveau.alerte),
        Phase(nom="Récolte", icone="🔵", periode="Oct–Nov", pourcentage=20, niveau=Niveau.info),
    ],
)

RISQUES = Risques(
    score=6,
    libelle="RISQUE MODÉRÉ",
    niveau=Niveau.alerte,
    facteurs=[
        FacteurRisque(nom="Maladies fongiques", score=7, niveau=Niveau.alerte),
        FacteurRisque(nom="Ravageurs", score=5, niveau=Niveau.info),
        FacteurRisque(nom="Inondation", score=8, niveau=Niveau.danger),
        FacteurRisque(nom="Sécheresse", score=2, niveau=Niveau.succes),
    ],
)

# Valeurs lues sur les courbes de la maquette.
TEMPERATURES = [
    TemperatureJour(jour="Dim", max=33.5, min=28.25),
    TemperatureJour(jour="Lun", max=35.75, min=29),
    TemperatureJour(jour="Mar", max=32, min=27.5),
    TemperatureJour(jour="Mer", max=35, min=29.3),
    TemperatureJour(jour="Jeu", max=37.25, min=30.2),
    TemperatureJour(jour="Ven", max=34.25, min=28.55),
    TemperatureJour(jour="Sam", max=36.5, min=29.6),
]

SOL = [
    MesureSol(libelle="pH", valeur="6.2", pourcentage=52.8, niveau=Niveau.info),
    MesureSol(libelle="Humidité", valeur="64%", pourcentage=64, niveau=Niveau.succes),
    MesureSol(libelle="Nutriments", valeur="40%", pourcentage=40, niveau=Niveau.alerte),
]

RECOMMANDATIONS = [
    Recommandation(
        id=1,
        icone="🌾",
        titre="Semer le mil dans 48–72h",
        description="Agent Culture · Parcelle C · Conditions idéales",
        etiquette="URGENT",
        niveau=Niveau.succes,
    ),
    Recommandation(
        id=2,
        icone="🚧",
        titre="Drainer Parcelle D avant vendredi",
        description="Agent Météo · Risque inondation élevé (84%)",
        etiquette="CRITIQUE",
        niveau=Niveau.danger,
    ),
    Recommandation(
        id=3,
        icone="⚗️",
        titre="Amender le sol — Parcelle A",
        description="Agent Sol · Chaux agricole 200 kg/ha recommandé",
        etiquette="MODÉRÉ",
        niveau=Niveau.alerte,
    ),
    Recommandation(
        id=4,
        icone="🔄",
        titre="Rotation culturale — Parcelle B",
        description="Agent Sol · Jachère 6 semaines après récolte",
        etiquette="PLANIFIER",
        niveau=Niveau.info,
    ),
    Recommandation(
        id=5,
        icone="💧",
        titre="Irrigation optimale — 6h du matin",
        description="Agent Température · Éviter stress thermique",
        etiquette="INFO",
        niveau=Niveau.succes,
    ),
]


def calculer_stats(nb_parcelles: int, ajouts_du_mois: int) -> list[Stat]:
    """Parcelles et alertes sont comptées ; le reste est fictif."""
    nb_alertes = sum(a.niveau in (Niveau.alerte, Niveau.danger) for a in ALERTES)
    return [
        Stat(
            icone="🌾",
            valeur=str(nb_parcelles),
            libelle="Parcelles actives",
            niveau=Niveau.info,
            tendance=f"↑ +{ajouts_du_mois} ce mois" if ajouts_du_mois else "Aucun ajout ce mois",
            tendance_positive=True,
        ),
        Stat(
            icone="🤖",
            valeur="5/5",
            libelle="Agents IA actifs",
            niveau=Niveau.succes,
            tendance="✓ Tous opérationnels",
            tendance_positive=True,
        ),
        Stat(
            icone="⚠️",
            valeur=str(nb_alertes),
            libelle="Alertes en cours",
            niveau=Niveau.alerte,
            tendance="↑ +2 vs hier",
            tendance_positive=False,
        ),
        Stat(
            icone="📈",
            valeur="+28%",
            libelle="Rendement estimé",
            niveau=Niveau.succes,
            tendance="↑ vs saison dernière",
            tendance_positive=True,
        ),
    ]
