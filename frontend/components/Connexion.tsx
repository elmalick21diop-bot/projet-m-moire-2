"use client";

import { useEffect, useRef, useState, useTransition, type FormEvent } from "react";
import { seConnecter, seDeconnecter } from "@/app/actions";

export default function Connexion({ connecte }: { connecte: boolean }) {
  const [ouvert, setOuvert] = useState(false);
  const [enCours, demarrer] = useTransition();

  if (connecte) {
    return (
      <button
        className="btn btn-ghost"
        disabled={enCours}
        onClick={() => demarrer(() => seDeconnecter())}
      >
        Se déconnecter
      </button>
    );
  }

  return (
    <>
      <button className="btn btn-primary" onClick={() => setOuvert(true)}>
        🔑 Se connecter
      </button>
      {ouvert && <DialogueConnexion onFermer={() => setOuvert(false)} />}
    </>
  );
}

function DialogueConnexion({ onFermer }: { onFermer: () => void }) {
  const dialogue = useRef<HTMLDialogElement>(null);
  const [motDePasse, setMotDePasse] = useState("");
  const [erreur, setErreur] = useState<string | null>(null);
  const [enCours, demarrer] = useTransition();

  useEffect(() => {
    if (!dialogue.current?.open) dialogue.current?.showModal();
  }, []);

  const envoyer = (e: FormEvent) => {
    e.preventDefault();
    if (enCours) return;
    setErreur(null);
    demarrer(async () => {
      try {
        const message = await seConnecter(motDePasse);
        if (message) setErreur(message);
        else dialogue.current?.close();
      } catch {
        setErreur("La connexion a échoué. Réessayez.");
      }
    });
  };

  return (
    <dialog
      ref={dialogue}
      className="dialogue"
      aria-labelledby="titre-connexion"
      onClose={onFermer}
    >
      <form onSubmit={envoyer}>
        <h2 id="titre-connexion" className="widget-title">
          Connexion
        </h2>
        <p className="dialogue-aide">Nécessaire pour modifier les parcelles.</p>
        <label>
          Mot de passe
          <input
            type="password"
            required
            autoComplete="current-password"
            value={motDePasse}
            onChange={(e) => setMotDePasse(e.target.value)}
          />
        </label>
        {erreur && (
          <p className="dialogue-erreur" role="alert">
            {erreur}
          </p>
        )}
        <div className="dialogue-actions">
          <button
            type="button"
            className="btn btn-ghost"
            onClick={() => dialogue.current?.close()}
          >
            Annuler
          </button>
          <button type="submit" className="btn btn-primary" disabled={enCours}>
            {enCours ? "Connexion…" : "Se connecter"}
          </button>
        </div>
      </form>
    </dialog>
  );
}
