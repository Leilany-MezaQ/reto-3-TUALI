import { useState, useEffect, useRef, useCallback } from "react";
import { Bot, X, Mic, MicOff, Send, Volume2, Sparkles } from "./icons";
import { useVoice } from "../context/VoiceContext";
import { useApp } from "../context/AppContext";
import { api } from "../services/api";

const FAQS = [
  "¿Cómo hago un pedido?",
  "¿Qué promociones hay?",
  "¿Cuántos puntos tengo?",
  "Quiero vender más",
  "¿Cómo va mi pedido?",
  "Vuelve a surtir",
];

export function AssistantBubble() {
  const { assistantOpen, setAssistantOpen, user } = useApp();
  const { supported, start, stop, listening } = useVoice();
  const [wakeEnabled, setWakeEnabled] = useState(false);

  // WAKE WORD: escucha continua mientras el asistente está cerrado.
  // Al oír la palabra clave (p.ej. "hola tuali") ABRE la IA. (bug corregido)
  useEffect(() => {
    if (!wakeEnabled || assistantOpen || !supported || !user) { return; }
    const wake = (user.wake_word || "hola tuali").toLowerCase();
    const check = (t) => {
      if (t && t.toLowerCase().includes(wake)) { stop(); setAssistantOpen(true); }
    };
    start({ continuous: true, onInterim: check, onFinal: check });
    return () => stop();
  }, [wakeEnabled, assistantOpen, supported, user, start, stop, setAssistantOpen]);

  return (
    <>
      {supported && user && (
        <button
          className="faq-chip"
          style={{ position: "fixed", bottom: 160, right: 16, zIndex: 41, background: wakeEnabled ? "var(--tuali-green)" : "var(--gray-100)", color: wakeEnabled ? "#fff" : "var(--text)" }}
          onClick={() => setWakeEnabled((v) => !v)}
          title='Activar palabra clave'>
          <Volume2 size={14} /> {wakeEnabled ? `Di "${user.wake_word}"` : "Palabra clave"}
        </button>
      )}
      <button className={`assistant-fab ${listening && wakeEnabled && !assistantOpen ? "listening" : ""}`}
        onClick={() => setAssistantOpen(true)} aria-label="Abrir asistente Tuali">
        <Bot size={28} />
      </button>
      {assistantOpen && <AssistantPanel />}
    </>
  );
}

function AssistantPanel() {
  const { setAssistantOpen, navigate, searchAndGo, refreshCart, user } = useApp();
  const { supported, start, stop, speak, cancelSpeak, listening } = useVoice();
  const [msgs, setMsgs] = useState([]);
  const [live, setLive] = useState("");
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const chatRef = useRef(null);
  const liveBaseRef = useRef("");

  useEffect(() => {
    (async () => {
      try {
        const h = await api.agentHistory();
        if (h.length) setMsgs(h.map((m) => ({ role: m.role, text: m.text })));
        else setMsgs([{ role: "agent", text: `Hola ${user?.nombre?.split(" ")[0] || ""}, soy tu asistente Tuali. Puedes hablarme o escribirme. ¿En qué te ayudo para hacer crecer tu negocio?` }]);
      } catch (_) {}
      // saluda por voz al abrir
      speak("Hola, soy tu asistente Tuali. Dime qué necesitas.");
      // pregunta encolada desde Soporte u otra pantalla
      if (window.__tualiPending) { const q = window.__tualiPending; window.__tualiPending = null; setTimeout(() => sendMessage(q), 300); }
    })();
    return () => { stop(); cancelSpeak(); };
  }, []);

  useEffect(() => { chatRef.current?.scrollTo(0, chatRef.current.scrollHeight); }, [msgs, live]);

  // ejecuta la directiva que devuelve el backend
  const runAction = useCallback(async (action) => {
    if (!action) return;
    switch (action.type) {
      case "navigate": navigate(action.to); setAssistantOpen(false); break;
      case "search": searchAndGo(action.query || ""); setAssistantOpen(false); break;
      case "cart_updated": await refreshCart(); break;
      case "open_goal": navigate("gana"); setAssistantOpen(false); break;
      default: break; // confirm / show_* se quedan en el chat
    }
  }, [navigate, searchAndGo, refreshCart, setAssistantOpen]);

  const sendMessage = useCallback(async (raw) => {
    const t = (raw || "").trim();
    if (!t || busy) return;
    setBusy(true);
    setLive("");
    setMsgs((m) => [...m, { role: "user", text: t }]);
    try {
      const res = await api.agent(t);
      setMsgs((m) => [...m, { role: "agent", text: res.reply }]);
      await runAction(res.action);
      await speak(res.reply);
      // Flujo de confirmación por voz: si pide confirmar, vuelve a escuchar sí/no
      if (res.action?.type === "confirm") {
        startListening(true);
      }
    } catch (e) {
      setMsgs((m) => [...m, { role: "agent", text: "Tuve un problema para procesarlo. ¿Me lo repites?" }]);
    } finally {
      setBusy(false);
    }
  }, [busy, runAction, speak]);

  // Captura de voz (comando / confirmación). Voz primero, texto opcional.
  const startListening = useCallback((confirmMode = false) => {
    if (!supported) return;
    cancelSpeak();
    liveBaseRef.current = "";
    start({
      continuous: false,
      onInterim: (txt) => setLive(txt),
      onFinal: (txt) => { setLive(""); sendMessage(txt); },
      onEnd: () => setLive(""),
    });
  }, [supported, start, cancelSpeak, sendMessage]);

  const toggleMic = () => { if (listening) { stop(); setLive(""); } else { startListening(); } };

  return (
    <div className="assistant-panel">
      <div className="assistant-head">
        <Bot size={24} />
        <h3>Asistente Tuali</h3>
        <button onClick={() => { stop(); cancelSpeak(); setAssistantOpen(false); }} aria-label="Cerrar"><X size={20} /></button>
      </div>

      <div className="chat" ref={chatRef}>
        {msgs.map((m, i) => <div key={i} className={`msg ${m.role}`}>{m.text}</div>)}
        {msgs.length <= 1 && (
          <div style={{ marginTop: 8 }}>
            <div style={{ fontSize: ".8em", color: "var(--muted)", marginBottom: 4 }}>
              <Sparkles size={14} style={{ verticalAlign: "-2px" }} /> Preguntas frecuentes:
            </div>
            {FAQS.map((q) => <span key={q} className="faq-chip" onClick={() => sendMessage(q)}>{q}</span>)}
          </div>
        )}
      </div>

      <div className="live-cap">{listening ? (live || "Escuchando...") : ""}</div>

      <div className="composer">
        <button className={`mic-btn ${listening ? "on" : ""}`} onClick={toggleMic} aria-label="Hablar"
          disabled={!supported}>
          {listening ? <MicOff size={22} /> : <Mic size={22} />}
        </button>
        <input value={text} placeholder="O escribe aquí..." onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter") { sendMessage(text); setText(""); } }} />
        <button className="send-btn" onClick={() => { sendMessage(text); setText(""); }} aria-label="Enviar"><Send size={20} /></button>
      </div>
    </div>
  );
}
