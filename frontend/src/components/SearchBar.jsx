import { useState, useEffect, useRef } from "react";
import { Search, Mic, MicOff } from "./icons";
import { useVoice } from "../context/VoiceContext";
import { useApp } from "../context/AppContext";

export default function SearchBar() {
  const { searchQuery, setSearchQuery, searchAndGo } = useApp();
  const { supported, start, stop, listening } = useVoice();
  const [dictating, setDictating] = useState(false);
  const baseRef = useRef("");

  useEffect(() => () => stop(), [stop]);

  // Dictado por voz: mientras hablas, el texto aparece en la barra (como en el dossier)
  const toggleDictation = () => {
    if (dictating) { stop(); setDictating(false); return; }
    baseRef.current = searchQuery ? searchQuery + " " : "";
    setDictating(true);
    start({
      continuous: false,
      onInterim: (t) => setSearchQuery(baseRef.current + t),
      onFinal: (t) => { const q = (baseRef.current + t).trim(); setSearchQuery(q); setDictating(false); if (q) searchAndGo(q); },
      onEnd: () => setDictating(false),
    });
  };

  return (
    <div className={`searchbar ${dictating ? "listening" : ""}`}>
      <Search size={20} color="var(--muted)" />
      <input
        value={searchQuery}
        placeholder={dictating ? "Escuchando..." : "Buscar"}
        onChange={(e) => setSearchQuery(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && searchAndGo(searchQuery)}
        aria-label="Buscar productos"
      />
      {supported && (
        <button onClick={toggleDictation} aria-label="Buscar por voz"
          style={{ background: "none", border: "none", cursor: "pointer", color: dictating ? "var(--accent)" : "var(--muted)" }}>
          {dictating ? <MicOff size={20} /> : <Mic size={20} />}
        </button>
      )}
    </div>
  );
}
