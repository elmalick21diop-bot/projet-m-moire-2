import type { CSSProperties } from "react";
import {
  COULEUR,
  FOND,
  type MesureSol,
  type Recommandation,
  type Risques,
  type TemperatureJour,
} from "@/lib/api";

export function RisquesWidget({ risques }: { risques: Risques }) {
  const couleur = COULEUR[risques.niveau];
  const anneau = {
    "--risk-color": couleur,
    "--risk-pct": `${risques.score * 36}deg`,
  } as CSSProperties;

  return (
    <div className="risk-meter">
      <div className="widget-header">
        <div className="widget-title">⚠️ Score de Risque Global</div>
      </div>
      <div className="risk-score-ring" style={anneau}>
        <div>
          <div className="risk-score-val" style={{ color: couleur }}>
            {risques.score}
          </div>
          <div className="risk-score-lbl">/10</div>
        </div>
      </div>
      <div
        style={{
          textAlign: "center",
          fontSize: 12,
          color: couleur,
          fontWeight: 700,
          marginBottom: 12,
        }}
      >
        ⚡ {risques.libelle}
      </div>
      <div className="risk-factors">
        {risques.facteurs.map((f) => (
          <div className="risk-factor" key={f.nom}>
            <span>{f.nom}</span>
            <div className="rfbar">
              <div
                className="rfbar-fill"
                style={{ width: `${f.score * 10}%`, background: COULEUR[f.niveau] }}
              />
            </div>
            <span style={{ fontSize: 11, color: COULEUR[f.niveau] }}>{f.score}/10</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// Échelle du graphique : 38° à y=40, puis 6° tous les 40 px.
const GRADUATIONS = [38, 32, 26];
const versY = (temperature: number) => 40 + ((38 - temperature) * 40) / 6;
const versX = (index: number, total: number) => 30 + (index * 260) / Math.max(total - 1, 1);

export function TemperaturesEtSol({
  temperatures,
  sol,
}: {
  temperatures: TemperatureJour[];
  sol: MesureSol[];
}) {
  const points = temperatures.map((t, i) => ({
    jour: t.jour,
    x: versX(i, temperatures.length),
    yMax: versY(t.max),
    yMin: versY(t.min),
  }));
  const courbeMax = points.map((p) => `${p.x},${p.yMax}`).join(" ");
  const courbeMin = points.map((p) => `${p.x},${p.yMin}`).join(" ");

  return (
    <div className="temp-chart">
      <div className="widget-header">
        <div className="widget-title">🌡️ Températures — {temperatures.length} Jours</div>
      </div>
      <div className="chart-area">
        <svg className="chart-svg" viewBox="0 0 300 160" preserveAspectRatio="none">
          <defs>
            <linearGradient id="tgrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#2979ff" stopOpacity=".4" />
              <stop offset="100%" stopColor="#2979ff" stopOpacity="0" />
            </linearGradient>
          </defs>
          {GRADUATIONS.map((g) => (
            <g key={g}>
              <line
                x1="0"
                y1={versY(g)}
                x2="300"
                y2={versY(g)}
                stroke="rgba(255,255,255,.06)"
                strokeWidth="1"
              />
              <text x="4" y={versY(g) - 2} fill="rgba(255,255,255,.3)" fontSize="9">
                {`${g}°`}
              </text>
            </g>
          ))}
          <polygon points={`30,155 ${courbeMax} 290,155`} fill="url(#tgrad)" />
          <polyline
            points={courbeMax}
            fill="none"
            stroke="#42a5f5"
            strokeWidth="2.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <polyline
            points={courbeMin}
            fill="none"
            stroke="#2979ff"
            strokeWidth="1.5"
            strokeDasharray="4,3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          {points.map((p) => (
            <g key={p.jour}>
              <circle cx={p.x} cy={p.yMax} r="3.5" fill="#42a5f5" />
              <text x={p.x - 8} y="148" fill="rgba(255,255,255,.4)" fontSize="9">
                {p.jour}
              </text>
            </g>
          ))}
        </svg>
      </div>
      <div className="widget-header" style={{ borderTop: "1px solid var(--glassbr)" }}>
        <div className="widget-title">🌱 Analyse du Sol</div>
      </div>
      <div className="soil-gauges">
        {sol.map((m) => (
          <div className="gauge-cell" key={m.libelle}>
            <div
              className="gauge-ring"
              style={
                {
                  "--color": COULEUR[m.niveau],
                  "--pct": `${m.pourcentage * 3.6}deg`,
                } as CSSProperties
              }
            >
              <span className="gauge-val">{m.valeur}</span>
            </div>
            <div className="gauge-label">{m.libelle}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function RecommandationsWidget({
  recommandations,
}: {
  recommandations: Recommandation[];
}) {
  return (
    <div className="reco-widget">
      <div className="widget-header">
        <div className="widget-title">💡 Recommandations IA</div>
      </div>
      {recommandations.map((r) => (
        <div className="reco-item" key={r.id}>
          <div className="reco-icon" style={{ background: FOND[r.niveau] }}>
            {r.icone}
          </div>
          <div className="reco-body">
            <div className="rtitle">{r.titre}</div>
            <div className="rdesc">{r.description}</div>
          </div>
          <div
            className="reco-tag"
            style={{ background: FOND[r.niveau], color: COULEUR[r.niveau] }}
          >
            {r.etiquette}
          </div>
        </div>
      ))}
    </div>
  );
}
