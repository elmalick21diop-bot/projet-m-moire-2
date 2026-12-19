"use client";

import { useState } from "react";
import type { Agent, Niveau } from "@/lib/api";

const CLASSE_STATUT: Record<Niveau, string> = {
  succes: "status-ok",
  info: "status-ok",
  alerte: "status-warn",
  danger: "status-alert",
};

export default function AgentsGrid({ agents }: { agents: Agent[] }) {
  const [selection, setSelection] = useState(agents[0]?.id);

  return (
    <div className="agents-grid fade-in-delay-2">
      {agents.map((agent) => (
        <div
          key={agent.id}
          className={`agent-card ${selection === agent.id ? "active" : ""}`}
          onClick={() => setSelection(agent.id)}
        >
          <span className="agent-emoji">{agent.icone}</span>
          <div className="agent-name">{agent.nom}</div>
          <div className={`agent-status ${CLASSE_STATUT[agent.niveau]}`}>{agent.statut}</div>
        </div>
      ))}
    </div>
  );
}
