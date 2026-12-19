"use client";

import { useEffect, useState } from "react";
import type { Utilisateur } from "@/lib/api";

interface Props {
  utilisateur: Utilisateur;
  nbAgents: number;
  nbAlertes: number;
}

interface Entree {
  id: string;
  icone: string;
  libelle: string;
  badge?: number;
}

export default function Navigation({ utilisateur, nbAgents, nbAlertes }: Props) {
  const [ouvert, setOuvert] = useState(false);
  const [page, setPage] = useState("dashboard");

  useEffect(() => {
    const surTouche = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOuvert(false);
    };
    document.addEventListener("keydown", surTouche);
    return () => document.removeEventListener("keydown", surTouche);
  }, []);

  const sections: { titre: string; entrees: Entree[] }[] = [
    {
      titre: "Tableau de bord",
      entrees: [
        { id: "dashboard", icone: "📊", libelle: "Tableau de bord" },
        { id: "agents", icone: "🤖", libelle: "Agents IA", badge: nbAgents },
        { id: "parcelles", icone: "🗺️", libelle: "Mes Parcelles" },
      ],
    },
    {
      titre: "Analyse",
      entrees: [
        { id: "risques", icone: "⚠️", libelle: "Risques", badge: nbAlertes },
        { id: "calendrier", icone: "📅", libelle: "Calendrier Cultural" },
        { id: "sol", icone: "🌱", libelle: "Analyse du Sol" },
        { id: "meteo", icone: "🌦️", libelle: "Météo & Températures" },
      ],
    },
    {
      titre: "Gestion",
      entrees: [
        { id: "rapports", icone: "📄", libelle: "Rapports" },
        { id: "parametres", icone: "⚙️", libelle: "Paramètres" },
      ],
    },
  ];

  // Comme dans la maquette, une entrée change seulement de surbrillance :
  // les pages correspondantes n'existent pas encore.
  const choisir = (id: string) => {
    setPage(id);
    setOuvert(false);
  };

  return (
    <>
      <div className={`overlay ${ouvert ? "open" : ""}`} onClick={() => setOuvert(false)} />

      <div className="topbar">
        <button
          className="hamburger"
          aria-label="Menu"
          aria-expanded={ouvert}
          onClick={() => setOuvert(!ouvert)}
        >
          ☰
        </button>
        <div className="topbar-logo">
          Agri<span>Smart</span> IA
        </div>
        <div className="notif-btn">
          🔔
          <div className="dot" />
        </div>
      </div>

      <aside className={`sidebar ${ouvert ? "open" : ""}`}>
        <div className="sidebar-logo">
          <div className="logo-hex">🌿</div>
          <div className="logo-title">AgriSmart IA</div>
          <div className="logo-sub">Agriculture Intelligente</div>
        </div>

        {sections.map((section) => (
          <div key={section.titre}>
            <div className="nav-section">{section.titre}</div>
            {section.entrees.map((e) => (
              <div
                key={e.id}
                className={`nav-item ${page === e.id ? "active" : ""}`}
                onClick={() => choisir(e.id)}
              >
                <span className="icon">{e.icone}</span> {e.libelle}
                {e.badge ? <span className="badge">{e.badge}</span> : null}
              </div>
            ))}
          </div>
        ))}

        <div className="sidebar-user">
          <div className="user-avatar">{utilisateur.initiales}</div>
          <div>
            <div className="user-name">{utilisateur.nom}</div>
            <div className="user-role">{utilisateur.role}</div>
          </div>
        </div>
      </aside>
    </>
  );
}
