import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import type { ReactNode } from "react";
import "./globals.css";

const outfit = Outfit({ subsets: ["latin"], variable: "--font-outfit" });

export const metadata: Metadata = {
  title: "AgriSmart IA — Agriculture Intelligente",
  description:
    "AgriSmart IA — Plateforme d'Agriculture Intelligente avec Agents IA pour le Sénégal",
  authors: [{ name: "El Hadji Malick Diop" }],
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr" className={outfit.variable}>
      <body>
        <div className="bg">
          <div className="orb orb1" />
          <div className="orb orb2" />
          <div className="orb orb3" />
        </div>
        {children}
      </body>
    </html>
  );
}
