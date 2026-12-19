"use client";

import { useState } from "react";
import DialogueParcelle from "@/components/DialogueParcelle";

export default function NouvelleParcelle() {
  const [ouvert, setOuvert] = useState(false);

  return (
    <>
      <button className="btn btn-primary" onClick={() => setOuvert(true)}>
        ➕ Nouvelle Parcelle
      </button>
      {ouvert && <DialogueParcelle onFermer={() => setOuvert(false)} />}
    </>
  );
}
