import { cookies } from "next/headers";
import { API_URL, type Session } from "@/lib/api";

// Réservé au serveur : le jeton n'est jamais transmis au JavaScript du navigateur.

const COOKIE = "agrismart_session";
const DUREE = 7 * 24 * 3600; // même durée que DUREE_SESSION dans backend/app/auth.py

export async function enTeteConnexion(): Promise<Record<string, string>> {
  const jeton = (await cookies()).get(COOKIE)?.value;
  return jeton ? { Authorization: `Bearer ${jeton}` } : {};
}

export async function enregistrerJeton(jeton: string): Promise<void> {
  (await cookies()).set(COOKIE, jeton, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: DUREE,
  });
}

export async function effacerJeton(): Promise<void> {
  (await cookies()).delete(COOKIE);
}

export async function getSession(): Promise<Session> {
  const reponse = await fetch(`${API_URL}/api/session`, {
    headers: await enTeteConnexion(),
    cache: "no-store",
    signal: AbortSignal.timeout(20_000),
  });
  if (!reponse.ok) throw new Error(`L'API a répondu ${reponse.status}`);
  return reponse.json();
}
