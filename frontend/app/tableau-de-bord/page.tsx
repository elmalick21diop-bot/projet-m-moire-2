import { connection } from "next/server";
import AgentsGrid from "@/components/AgentsGrid";
import {
  RecommandationsWidget,
  RisquesWidget,
  TemperaturesEtSol,
} from "@/components/Analyses";
import CarteParcelles from "@/components/CarteParcelles";
import MeteoWidget from "@/components/MeteoWidget";
import Navigation from "@/components/Navigation";
import PageHeader from "@/components/PageHeader";
import { AlertesWidget, CalendrierWidget } from "@/components/Suivi";
import { COULEUR, getDashboard } from "@/lib/api";
import { getSession } from "@/lib/session";

export default async function Page() {
  await connection(); // données lues à chaque requête, jamais pendant le build

  const donnees = await Promise.all([getDashboard(), getSession()]).catch((erreur: unknown) => {
    console.error("Chargement du tableau de bord impossible :", erreur);
    return null;
  });

  if (!donnees) {
    return (
      <div className="api-error" role="alert">
        <h1>Service indisponible</h1>
        <p>Impossible de charger les données. Vérifiez que l&apos;API est démarrée.</p>
        <a className="btn btn-primary" href="/tableau-de-bord">
          Réessayer
        </a>
      </div>
    );
  }

  const [d, session] = donnees;
  const nbAlertes = d.alertes.filter(
    (a) => a.niveau === "alerte" || a.niveau === "danger",
  ).length;

  // Aucun rendement n'a été mesuré : une API plus ancienne peut encore envoyer cette valeur.
  const stats = d.stats.filter((s) => !s.libelle.startsWith("Rendement"));

  return (
    <>
      <Navigation
        utilisateur={d.utilisateur}
        nbAgents={d.agents.filter((a) => a.id !== "sol").length}
        nbAlertes={nbAlertes}
      />
      <main className="main">
        <PageHeader exploitation={d.exploitation} session={session} />

        <p className="demo-note">
          🧪 <strong>Données de démonstration.</strong> Les valeurs de cette page sont des exemples,
          pas des mesures. Les données météo réelles sont dans{" "}
          <a href="/">l&apos;application</a>.
        </p>

        <div className="stats-grid fade-in-delay-1">
          {stats.map((s) => (
            <div className="stat-card" key={s.libelle}>
              <div className="stat-icon">{s.icone}</div>
              <div className="stat-value" style={{ color: COULEUR[s.niveau] }}>
                {s.valeur}
              </div>
              <div className="stat-label">{s.libelle}</div>
              <div className={`stat-trend ${s.tendance_positive ? "trend-up" : "trend-down"}`}>
                {s.tendance.includes("vs hier") ? "Exemple" : s.tendance}
              </div>
            </div>
          ))}
        </div>

        <div className="section-title fade-in-delay-2">🤖 Agents IA — Exemple d’état</div>
        <AgentsGrid agents={d.agents} />

        <div className="main-row fade-in-delay-2">
          <CarteParcelles parcelles={d.parcelles} modifiable={session.connecte} />
          <MeteoWidget meteo={d.meteo} exploitation={d.exploitation} />
        </div>

        <div className="two-col fade-in-delay-3">
          <AlertesWidget alertes={d.alertes} />
          <CalendrierWidget calendrier={d.calendrier} />
        </div>

        <div className="section-title fade-in-delay-3">📊 Analyses Détaillées</div>
        <div className="bottom-row fade-in-delay-3">
          <RisquesWidget risques={d.risques} />
          <TemperaturesEtSol temperatures={d.temperatures} sol={d.sol} />
          <RecommandationsWidget recommandations={d.recommandations} />
        </div>
      </main>
    </>
  );
}
