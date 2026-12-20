import { API_URL } from "@/lib/api";

// Relais vers l'API FastAPI pour les appels faits depuis le site vitrine (public/agrismart.html).
// Seules les routes publiques sont relayées ; les routes protégées passent par les actions serveur.
const AUTORISEES = [/^health$/, /^regions$/, /^meteo\/reelle$/, /^fiches(\/[\w.-]+)?$/, /^contact$/];

async function relayer(request: Request, ctx: RouteContext<"/api/[...chemin]">) {
  const { chemin } = await ctx.params;
  const route = chemin.join("/");
  if (!AUTORISEES.some((r) => r.test(route))) {
    return Response.json({ detail: "Route inconnue." }, { status: 404 });
  }
  const url = new URL(request.url);
  try {
    const reponse = await fetch(`${API_URL}/api/${route}${url.search}`, {
      method: request.method,
      headers: { "Content-Type": "application/json" },
      body: request.method === "POST" ? await request.text() : undefined,
      cache: "no-store",
      signal: AbortSignal.timeout(20_000),
    });
    return new Response(reponse.body, {
      status: reponse.status,
      headers: { "Content-Type": reponse.headers.get("Content-Type") ?? "application/json" },
    });
  } catch (erreur) {
    console.error("API injoignable :", erreur);
    return Response.json({ detail: "Service indisponible." }, { status: 503 });
  }
}

export const GET = relayer;
export const POST = relayer;
