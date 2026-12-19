import type { Exploitation, Meteo } from "@/lib/api";

export default function MeteoWidget({
  meteo,
  exploitation,
}: {
  meteo: Meteo;
  exploitation: Exploitation;
}) {
  const cellules = [
    { libelle: "Humidité", valeur: `${meteo.humidite}%` },
    { libelle: "Vent", valeur: `${meteo.vent_kmh} km/h` },
    { libelle: "Pluie prévue", valeur: `${meteo.pluie_mm} mm` },
    { libelle: "UV Index", valeur: `${meteo.uv_index} — ${meteo.uv_libelle}` },
  ];

  return (
    <div className="weather-widget">
      <div className="weather-header">
        <div className="weather-icon">{meteo.icone}</div>
        <div className="weather-temp">{meteo.temperature}°</div>
        <div className="weather-desc">{meteo.description}</div>
        <div className="weather-city">
          📍 {exploitation.ville}, {exploitation.pays}
        </div>
      </div>
      <div className="weather-grid">
        {cellules.map((c) => (
          <div className="weather-cell" key={c.libelle}>
            <div className="weather-cell-label">{c.libelle}</div>
            <div className="weather-cell-val">{c.valeur}</div>
          </div>
        ))}
      </div>
      <div className="forecast-row">
        <div className="section-title" style={{ fontSize: 12, marginBottom: 10 }}>
          Prévisions {meteo.previsions.length} jours
        </div>
        <div className="forecast-days">
          {meteo.previsions.map((p) => (
            <div className="forecast-day" key={p.jour}>
              <div className="day">{p.jour}</div>
              <div className="ficon">{p.icone}</div>
              <div className="ftemp">{p.temperature}°</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
