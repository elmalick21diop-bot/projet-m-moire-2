"use client";

import {
  useEffect,
  useRef,
  useState,
  useTransition,
  type FormEvent,
  type MouseEvent,
} from "react";
import { creerParcelle, modifierParcelle, supprimerParcelle } from "@/app/actions";
import type { NouvelleParcelle, Parcelle } from "@/lib/api";

const CULTURES = ["Mil", "Arachide", "Sorgho", "Maïs", "Niébé", "Riz", "Maraîchage"];

interface Props {
  /** Parcelle à modifier ; absente pour une création. */
  parcelle?: Parcelle;
  onFermer: () => void;
}

/** S'ouvre dès son montage ; le parent le retire quand `onFermer` est appelé. */
export default function DialogueParcelle({ parcelle, onFermer }: Props) {
  const dialogue = useRef<HTMLDialogElement>(null);
  const [champs, setChamps] = useState<NouvelleParcelle>({
    nom: parcelle?.nom ?? "",
    culture: parcelle?.culture ?? "",
    carte_x: parcelle?.carte_x ?? 50,
    carte_y: parcelle?.carte_y ?? 50,
  });
  const [confirmation, setConfirmation] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [enCours, demarrer] = useTransition();

  useEffect(() => {
    if (!dialogue.current?.open) dialogue.current?.showModal();
  }, []);

  const fermer = () => dialogue.current?.close();
  const modifier = (valeurs: Partial<NouvelleParcelle>) =>
    setChamps((c) => ({ ...c, ...valeurs }));

  const placer = (e: MouseEvent<HTMLDivElement>) => {
    const cadre = e.currentTarget.getBoundingClientRect();
    const pourcentage = (valeur: number) => Math.min(100, Math.max(0, Math.round(valeur * 100)));
    modifier({
      carte_x: pourcentage((e.clientX - cadre.left) / cadre.width),
      carte_y: pourcentage((e.clientY - cadre.top) / cadre.height),
    });
  };

  const executer = (action: () => Promise<string | null>) => {
    if (enCours) return;
    setErreur(null);
    demarrer(async () => {
      try {
        const message = await action();
        if (message) setErreur(message);
        else fermer();
      } catch {
        setErreur("L'opération a échoué. Réessayez.");
      }
    });
  };

  const envoyer = (e: FormEvent) => {
    e.preventDefault();
    executer(() =>
      parcelle ? modifierParcelle(parcelle.id, champs) : creerParcelle(champs),
    );
  };

  return (
    <dialog
      ref={dialogue}
      className="dialogue"
      aria-labelledby="titre-parcelle"
      onClose={onFermer}
    >
      <form onSubmit={envoyer}>
        <h2 id="titre-parcelle" className="widget-title">
          {parcelle ? `Modifier ${parcelle.nom}` : "Nouvelle parcelle"}
        </h2>

        <label>
          Nom
          <input
            required
            maxLength={60}
            placeholder="Parcelle E"
            value={champs.nom}
            onChange={(e) => modifier({ nom: e.target.value })}
          />
        </label>

        <label>
          Culture
          <input
            required
            maxLength={60}
            list="cultures"
            placeholder="Mil"
            value={champs.culture}
            onChange={(e) => modifier({ culture: e.target.value })}
          />
        </label>
        <datalist id="cultures">
          {CULTURES.map((c) => (
            <option key={c} value={c} />
          ))}
        </datalist>

        <div className="dialogue-aide">Cliquez sur la carte ou utilisez les curseurs.</div>
        <div className="map-body dialogue-carte" onClick={placer}>
          <div className="senegal-outline" />
          <div
            className="map-pin"
            style={{ top: `${champs.carte_y}%`, left: `${champs.carte_x}%` }}
          />
        </div>
        <label>
          Position horizontale
          <input
            type="range"
            value={champs.carte_x}
            onChange={(e) => modifier({ carte_x: Number(e.target.value) })}
          />
        </label>
        <label>
          Position verticale
          <input
            type="range"
            value={champs.carte_y}
            onChange={(e) => modifier({ carte_y: Number(e.target.value) })}
          />
        </label>

        {erreur && (
          <p className="dialogue-erreur" role="alert">
            {erreur}
          </p>
        )}

        {parcelle && confirmation ? (
          <div role="group" aria-label="Confirmer la suppression">
            <p className="dialogue-confirmation">
              Supprimer définitivement {parcelle.nom} ?
            </p>
            <div className="dialogue-actions">
              <button
                type="button"
                className="btn btn-ghost"
                autoFocus
                onClick={() => setConfirmation(false)}
              >
                Conserver
              </button>
              <button
                type="button"
                className="btn btn-danger"
                disabled={enCours}
                onClick={() => executer(() => supprimerParcelle(parcelle.id))}
              >
                {enCours ? "Suppression…" : "Oui, supprimer"}
              </button>
            </div>
          </div>
        ) : (
          <div className="dialogue-actions">
            {parcelle && (
              <button
                type="button"
                className="btn btn-ghost dialogue-supprimer"
                disabled={enCours}
                onClick={() => setConfirmation(true)}
              >
                Supprimer
              </button>
            )}
            <button type="button" className="btn btn-ghost" onClick={fermer}>
              Annuler
            </button>
            <button type="submit" className="btn btn-primary" disabled={enCours}>
              {enCours ? "Enregistrement…" : "Enregistrer"}
            </button>
          </div>
        )}
      </form>
    </dialog>
  );
}
