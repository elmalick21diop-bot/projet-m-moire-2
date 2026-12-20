"use server";

import { revalidatePath } from "next/cache";
import { API_URL, type NouvelleParcelle } from "@/lib/api";
import { effacerJeton, enregistrerJeton, enTeteConnexion } from "@/lib/session";

// Chaque action renvoie un message d'erreur, ou null en cas de succès.

export async function creerParcelle(parcelle: NouvelleParcelle): Promise<string | null> {
  return appeler("POST", "/api/parcelles", parcelle);
}

export async function modifierParcelle(
  id: number,
  parcelle: NouvelleParcelle,
): Promise<string | null> {
  return appeler("PUT", `/api/parcelles/${Number(id)}`, parcelle);
}

export async function supprimerParcelle(id: number): Promise<string | null> {
  return appeler("DELETE", `/api/parcelles/${Number(id)}`);
}

export async function seConnecter(motDePasse: string): Promise<string | null> {
  let reponse: Response;
  try {
    reponse = await fetch(`${API_URL}/api/connexion`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mot_de_passe: motDePasse }),
      signal: AbortSignal.timeout(20_000),
    });
  } catch (erreur) {
    console.error("Connexion impossible :", erreur);
    return "Le service est injoignable. Réessayez dans un instant.";
  }

  if (reponse.status === 401 || reponse.status === 422) return "Mot de passe incorrect.";
  if (reponse.status === 503) return "La connexion n'est pas configurée sur ce site.";
  if (!reponse.ok) return "La connexion a échoué. Réessayez.";

  const { jeton } = (await reponse.json()) as { jeton: string };
  await enregistrerJeton(jeton);
  revalidatePath("/tableau-de-bord");
  return null;
}

export async function seDeconnecter(): Promise<void> {
  await effacerJeton();
  revalidatePath("/tableau-de-bord");
}

async function appeler(
  method: string,
  chemin: string,
  corps?: NouvelleParcelle,
): Promise<string | null> {
  let reponse: Response;
  try {
    reponse = await fetch(`${API_URL}${chemin}`, {
      method,
      headers: {
        ...(await enTeteConnexion()),
        ...(corps && { "Content-Type": "application/json" }),
      },
      body: corps && JSON.stringify(corps),
      signal: AbortSignal.timeout(20_000),
    });
  } catch (erreur) {
    console.error(`${method} ${chemin} impossible :`, erreur);
    return "Le service est injoignable. Réessayez dans un instant.";
  }

  if (reponse.status === 401) return "Votre session a expiré. Rechargez la page et reconnectez-vous.";
  if (reponse.status === 404) return "Cette parcelle n'existe plus. Rechargez la page.";
  if (reponse.status === 409) return "Une parcelle porte déjà ce nom.";
  if (reponse.status === 422) return "Vérifiez le nom, la culture et la position.";
  if (!reponse.ok) return "L'opération a échoué. Réessayez.";

  revalidatePath("/tableau-de-bord");
  return null;
}
