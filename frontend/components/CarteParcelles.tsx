"use client";

import { useState } from "react";
import DialogueParcelle from "@/components/DialogueParcelle";
import { COULEUR, type Niveau, type Parcelle } from "@/lib/api";

const CLASSE_REPERE: Record<Niveau, string> = {
  succes: "",
  info: "",
  alerte: "warn",
  danger: "alert",
};

interface Props {
  parcelles: Parcelle[];
  modifiable: boolean;
}

export default function CarteParcelles({ parcelles, modifiable }: Props) {
  const [selection, setSelection] = useState<Parcelle | null>(null);

  return (
    <div className="map-widget">
      <div className="map-header">
        <div className="widget-title">🗺️ Carte des Parcelles</div>
        <button className="btn btn-ghost" style={{ padding: "6px 12px", fontSize: 12 }}>
          Plein écran
        </button>
      </div>
      <div className="map-body">
        <svg className="map-grid" viewBox="0 0 100 100" preserveAspectRatio="none">
          <defs>
            <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
              <path d="M 10 0 L 0 0 0 10" fill="none" stroke="#2979ff" strokeWidth=".3" />
            </pattern>
          </defs>
          <rect width="100" height="100" fill="url(#grid)" />
        </svg>
        <div className="senegal-outline" />
        {/* Raccourci à la souris ; la liste ci-dessous offre la même action au clavier. */}
        {parcelles.map((p) => (
          <div
            key={p.id}
            className={`map-pin ${CLASSE_REPERE[p.niveau]}`}
            style={{ top: `${p.carte_y}%`, left: `${p.carte_x}%` }}
            title={`${p.nom} — ${p.culture}`}
            onClick={modifiable ? () => setSelection(p) : undefined}
          />
        ))}
        <div className="map-legend">
          <span>
            <span className="legend-dot" style={{ background: "var(--success)" }} />
            Normal
          </span>
          <span>
            <span className="legend-dot" style={{ background: "var(--warn)" }} />
            Alerte
          </span>
          <span>
            <span className="legend-dot" style={{ background: "var(--danger)" }} />
            Danger
          </span>
        </div>
      </div>

      {parcelles.length > 0 ? (
        <ul className="parcelles-liste">
          {parcelles.map((p) => (
            <li key={p.id}>
              <button
                type="button"
                aria-label={modifiable ? `Modifier ${p.nom}, ${p.culture}` : undefined}
                disabled={!modifiable}
                onClick={() => setSelection(p)}
              >
                <span className="legend-dot" style={{ background: COULEUR[p.niveau] }} />
                <span className="parcelle-nom">{p.nom}</span>
                <span className="parcelle-culture">{p.culture}</span>
                {modifiable && <span aria-hidden="true">✏️</span>}
              </button>
            </li>
          ))}
        </ul>
      ) : (
        <p className="parcelles-vide">Aucune parcelle{modifiable ? ". Ajoutez-en une pour commencer." : " pour le moment."}</p>
      )}

      {modifiable && selection && (
        <DialogueParcelle
          key={selection.id}
          parcelle={selection}
          onFermer={() => setSelection(null)}
        />
      )}
    </div>
  );
}
