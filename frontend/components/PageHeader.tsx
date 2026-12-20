"use client";

import { useEffect, useState } from "react";
import Connexion from "@/components/Connexion";
import NouvelleParcelle from "@/components/NouvelleParcelle";
import type { Exploitation, Session } from "@/lib/api";

interface Props {
  exploitation: Exploitation;
  session: Session;
}

export default function PageHeader({ exploitation, session }: Props) {
  // L'heure est celle du navigateur : vide au rendu serveur, remplie ensuite.
  const [heure, setHeure] = useState<string | null>(null);

  useEffect(() => {
    const actualiser = () =>
      setHeure(
        new Date().toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" }),
      );
    actualiser();
    const minuteur = setInterval(actualiser, 60_000);
    return () => clearInterval(minuteur);
  }, []);

  const { ville, pays, saison, annee } = exploitation;
  const sousTitre = [`${ville}, ${pays}`, heure, `${saison} ${annee}`]
    .filter(Boolean)
    .join(" · ");

  return (
    <div className="page-header fade-in">
      <div>
        <div className="page-title">
          Tableau de <span>Bord</span>
        </div>
        <div className="page-subtitle">{sousTitre}</div>
      </div>
      <div className="header-actions">
        <a className="btn btn-ghost" href="/" style={{ textDecoration: "none" }}>
          ← Site AgriSmart
        </a>
        <button className="btn btn-ghost">📥 Exporter</button>
        {session.connecte && <NouvelleParcelle />}
        {session.connexion_requise && <Connexion connecte={session.connecte} />}
      </div>
    </div>
  );
}
