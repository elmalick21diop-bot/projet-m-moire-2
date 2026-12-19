// Types alignés sur backend/app/schemas.py.

export type Niveau = "succes" | "info" | "alerte" | "danger";

export interface Exploitation {
  ville: string;
  pays: string;
  saison: string;
  annee: number;
}

export interface Session {
  connexion_requise: boolean;
  connecte: boolean;
}

export interface Utilisateur {
  nom: string;
  role: string;
  initiales: string;
}

export interface Stat {
  icone: string;
  valeur: string;
  libelle: string;
  niveau: Niveau;
  tendance: string;
  tendance_positive: boolean;
}

export interface Agent {
  id: string;
  nom: string;
  icone: string;
  statut: string;
  niveau: Niveau;
}

export interface NouvelleParcelle {
  nom: string;
  culture: string;
  carte_x: number;
  carte_y: number;
}

export interface Parcelle extends NouvelleParcelle {
  id: number;
  niveau: Niveau;
}

export interface Meteo {
  icone: string;
  description: string;
  temperature: number;
  humidite: number;
  vent_kmh: number;
  pluie_mm: number;
  uv_index: number;
  uv_libelle: string;
  previsions: { jour: string; icone: string; temperature: number }[];
}

export interface Alerte {
  id: number;
  titre: string;
  description: string;
  niveau: Niveau;
  anciennete: string;
}

export interface Calendrier {
  annee: number;
  mois: { nom: string; type: "culture" | "repos" | null; actif: boolean }[];
  phases: {
    nom: string;
    icone: string;
    periode: string;
    pourcentage: number;
    niveau: Niveau;
  }[];
}

export interface Risques {
  score: number;
  libelle: string;
  niveau: Niveau;
  facteurs: { nom: string; score: number; niveau: Niveau }[];
}

export interface TemperatureJour {
  jour: string;
  max: number;
  min: number;
}

export interface MesureSol {
  libelle: string;
  valeur: string;
  pourcentage: number;
  niveau: Niveau;
}

export interface Recommandation {
  id: number;
  icone: string;
  titre: string;
  description: string;
  etiquette: string;
  niveau: Niveau;
}

export interface Dashboard {
  exploitation: Exploitation;
  utilisateur: Utilisateur;
  stats: Stat[];
  agents: Agent[];
  parcelles: Parcelle[];
  meteo: Meteo;
  alertes: Alerte[];
  calendrier: Calendrier;
  risques: Risques;
  temperatures: TemperatureJour[];
  sol: MesureSol[];
  recommandations: Recommandation[];
}

/** Couleur de texte ou de trait associée à un niveau. */
export const COULEUR: Record<Niveau, string> = {
  succes: "var(--success)",
  info: "var(--accent)",
  alerte: "var(--warn)",
  danger: "var(--danger)",
};

/** Fond translucide associé à un niveau. */
export const FOND: Record<Niveau, string> = {
  succes: "rgba(0,200,150,.15)",
  info: "rgba(41,121,255,.15)",
  alerte: "rgba(255,170,0,.15)",
  danger: "rgba(255,77,77,.15)",
};

/** Définie côté serveur seulement. */
export const API_URL = (process.env.API_URL ?? "http://127.0.0.1:8000").replace(/\/+$/, "");

/** Appelée uniquement depuis les composants serveur. */
export async function getDashboard(): Promise<Dashboard> {
  const reponse = await fetch(`${API_URL}/api/dashboard`, {
    cache: "no-store",
    signal: AbortSignal.timeout(20_000),
  });
  if (!reponse.ok) {
    throw new Error(`L'API a répondu ${reponse.status}`);
  }
  return reponse.json();
}
