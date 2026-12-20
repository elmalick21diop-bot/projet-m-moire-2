import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    return {
      // La page d'accueil est le site vitrine + l'application (fichier statique dans public/).
      // Le tableau de bord connecté à l'API est sur /tableau-de-bord.
      beforeFiles: [{ source: "/", destination: "/agrismart.html" }],
      afterFiles: [],
      fallback: [],
    };
  },
};

export default nextConfig;
