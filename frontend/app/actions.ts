"use server";

import { revalidatePath } from "next/cache";
import { API_URL, type NouvelleParcelle } from "@/lib/api";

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

async function appeler(
  method: string,
  chemin: string,
  corps?: NouvelleParcelle,
): Promise<string | null> {
  let reponse: Response;
  try {
    reponse = await fetch(`${API_URL}${chemin}`, {
      method,
      headers: corps && { "Content-Type": "application/json" },
      body: corps && JSON.stringify(corps),
      signal: AbortSignal.timeout(10_000),
    });
  } catch (erreur) {
    console.error(`${method} ${chemin} impossible :`, erreur);
    return "Le service est injoignable. Réessayez dans un instant.";
  }

  if (reponse.status === 404) return "Cette parcelle n'existe plus. Rechargez la page.";
  if (reponse.status === 409) return "Une parcelle porte déjà ce nom.";
  if (reponse.status === 422) return "Vérifiez le nom, la culture et la position.";
  if (!reponse.ok) return "L'opération a échoué. Réessayez.";

  revalidatePath("/");
  return null;
}
