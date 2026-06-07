import { createContext, useContext, useRef, useState, useCallback, useEffect } from "react";

const VoiceCtx = createContext(null);
export const useVoice = () => useContext(VoiceCtx);

const SR = typeof window !== "undefined"
  ? window.SpeechRecognition || window.webkitSpeechRecognition
  : null;

export function VoiceProvider({ children }) {
  const recRef = useRef(null);
  const handlersRef = useRef({});       // { onInterim, onFinal, onEnd, continuous }
  const wantRunningRef = useRef(false);  // si debe auto-reiniciar (modo continuo)
  const startingRef = useRef(false);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const supported = !!SR;

  // ---- construye / reusa el recognizer ----
  const ensureRec = useCallback(() => {
    if (recRef.current) return recRef.current;
    const r = new SR();
    r.lang = "es-MX";
    r.interimResults = true;
    r.maxAlternatives = 1;
    r.onresult = (e) => {
      let interim = "", final = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const t = e.results[i][0].transcript;
        if (e.results[i].isFinal) final += t; else interim += t;
      }
      const h = handlersRef.current;
      if (interim && h.onInterim) h.onInterim(interim.trim());
      if (final && h.onFinal) h.onFinal(final.trim());
    };
    r.onend = () => {
      setListening(false);
      const h = handlersRef.current;
      // auto-reinicio para modos continuos (wake-word / dictado largo)
      if (wantRunningRef.current) {
        try { setTimeout(() => { if (wantRunningRef.current) { r.start(); setListening(true); } }, 250); }
        catch (_) {}
      } else if (h.onEnd) h.onEnd();
    };
    r.onerror = (ev) => {
      if (ev.error === "no-speech" || ev.error === "aborted") return; // reintenta vía onend
      wantRunningRef.current = false;
      setListening(false);
    };
    recRef.current = r;
    return r;
  }, []);

  const stop = useCallback(() => {
    wantRunningRef.current = false;
    handlersRef.current = {};
    const r = recRef.current;
    if (r) { try { r.stop(); } catch (_) {} }
    setListening(false);
  }, []);

  const start = useCallback(({ continuous = false, onInterim, onFinal, onEnd } = {}) => {
    if (!supported) return;
    const r = ensureRec();
    // reinicia limpio
    try { r.stop(); } catch (_) {}
    handlersRef.current = { onInterim, onFinal, onEnd };
    wantRunningRef.current = continuous;
    r.continuous = continuous;
    if (startingRef.current) return;
    startingRef.current = true;
    setTimeout(() => {
      try { r.start(); setListening(true); } catch (_) { /* ya corriendo */ }
      startingRef.current = false;
    }, 200);
  }, [ensureRec, supported]);

  // ---- Text To Speech ----
  const speak = useCallback((text) => new Promise((resolve) => {
    if (!("speechSynthesis" in window) || !text) return resolve();
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "es-MX"; u.rate = 1; u.pitch = 1;
    const voices = window.speechSynthesis.getVoices();
    const v = voices.find((x) => x.lang?.startsWith("es"));
    if (v) u.voice = v;
    u.onstart = () => setSpeaking(true);
    u.onend = () => { setSpeaking(false); resolve(); };
    u.onerror = () => { setSpeaking(false); resolve(); };
    window.speechSynthesis.speak(u);
  }), []);

  const cancelSpeak = useCallback(() => {
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    setSpeaking(false);
  }, []);

  useEffect(() => () => stop(), [stop]);

  return (
    <VoiceCtx.Provider value={{ supported, listening, speaking, start, stop, speak, cancelSpeak }}>
      {children}
    </VoiceCtx.Provider>
  );
}
