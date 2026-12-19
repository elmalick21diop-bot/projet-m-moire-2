import { COULEUR, type Alerte, type Calendrier } from "@/lib/api";

export function AlertesWidget({ alertes }: { alertes: Alerte[] }) {
  return (
    <div className="alerts-widget">
      <div className="widget-header">
        <div className="widget-title">🚨 Alertes Actives</div>
        <span className="link-btn">Tout voir →</span>
      </div>
      <div className="alert-list">
        {alertes.map((a) => (
          <div className="alert-item" key={a.id}>
            <div className="alert-dot" style={{ background: COULEUR[a.niveau] }} />
            <div className="alert-text">
              <div className="atitle">{a.titre}</div>
              <div className="adesc">{a.description}</div>
            </div>
            <div className="alert-time">{a.anciennete}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function CalendrierWidget({ calendrier }: { calendrier: Calendrier }) {
  return (
    <div className="calendar-widget">
      <div className="cal-header">
        <div className="widget-title">📅 Calendrier Cultural {calendrier.annee}</div>
        <span className="link-btn">Détails →</span>
      </div>
      <div className="cal-months">
        {calendrier.mois.map((m) => (
          <div key={m.nom} className={`cal-month ${m.type ?? ""} ${m.actif ? "active" : ""}`}>
            {m.nom}
          </div>
        ))}
      </div>
      <div className="cal-phases">
        {calendrier.phases.map((p) => (
          <div className="cal-phase" key={p.nom}>
            <span className="phase-label">
              {p.icone} {p.nom}
            </span>
            <div className="phase-bar">
              <div
                className="phase-fill"
                style={{ width: `${p.pourcentage}%`, background: COULEUR[p.niveau] }}
              />
            </div>
            <span className="phase-dates">{p.periode}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
