import { useApp } from "../context/AppContext";
import { LifeBuoy, Bot } from "../components/icons";

const FAQ = [
  "¿Cómo hago un pedido por voz?",
  "¿Cuándo llega mi pedido?",
  "¿Cómo gano puntos?",
  "¿Cómo cambio el tamaño de letra?",
  "Quiero hablar con un agente",
];

export default function Support() {
  const { setAssistantOpen } = useApp();
  const ask = (q) => { window.__tualiPending = q; setAssistantOpen(true); };

  return (
    <div className="page">
      <div className="sup-hero"><LifeBuoy size={26} /><h2>Soporte</h2></div>
      <p className="sec-sub">Toca una pregunta y el asistente te responde. También puedes preguntarle por voz.</p>
      <div className="faq-list">
        {FAQ.map((q) => (
          <button key={q} className="faq-chip" onClick={() => ask(q)}>
            <Bot size={16} /><span>{q}</span>
          </button>
        ))}
      </div>
      <div className="sup-contact">
        <div>WhatsApp Tuali</div>
        <a className="btn-outline" href="https://wa.me/528000000000" target="_blank" rel="noreferrer">Abrir chat</a>
      </div>
    </div>
  );
}
