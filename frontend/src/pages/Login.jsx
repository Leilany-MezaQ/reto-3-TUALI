import { useState } from "react";
import { useApp } from "../context/AppContext";
import { Bot, X, Sparkles } from "../components/icons";

const PRE_FAQ = {
  "¿Qué es Tuali?": "Tuali es tu aliado de Arca Continental para surtir tu tienda y hacerla crecer desde el celular.",
  "¿Cómo me registro?": "Toca 'Crear cuenta', pon tu teléfono, un nombre y el nombre de tu negocio. ¡Listo!",
  "¿Cómo gano puntos?": "Por cada $20 en compras ganas 1 punto. También con retos. Los canjeas por producto.",
  "¿Hay asistente de voz?": "Sí. Dentro de la app puedes hablarle al asistente para pedir, buscar o resolver dudas.",
};

export default function Login() {
  const { login, register } = useApp();
  const [mode, setMode] = useState("login");
  const [f, setF] = useState({ telefono: "", password: "", nombre: "", negocio: "", wake_word: "hola tuali" });
  const [err, setErr] = useState("");
  const [help, setHelp] = useState(false);
  const [helpMsg, setHelpMsg] = useState("Hola, soy tu asistente. Te acompaño desde aquí. ¿Tienes dudas para registrarte?");

  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async () => {
    setErr("");
    try {
      if (mode === "login") await login(f.telefono, f.password);
      else await register({ telefono: f.telefono, password: f.password, nombre: f.nombre, negocio: f.negocio, wake_word: f.wake_word });
    } catch (e) { setErr(e.message); }
  };

  return (
    <div className="login-wrap">
      <div className="brand">túali<small>®</small></div>
      <p style={{ color: "#fff", opacity: .9, marginTop: 6 }}>Tu aliado para hacer crecer tu negocio.</p>

      <div className="login-card">
        <h2>{mode === "login" ? "Inicia sesión" : "Crea tu cuenta"}</h2>
        <p>{mode === "login" ? "Ingresa con tu teléfono" : "Empieza a surtir y a ganar"}</p>
        {mode === "register" && <>
          <input className="input" placeholder="Tu nombre" value={f.nombre} onChange={set("nombre")} />
          <input className="input" placeholder="Nombre del negocio" value={f.negocio} onChange={set("negocio")} />
        </>}
        <input className="input" placeholder="Teléfono (ej. 5211111111)" value={f.telefono} onChange={set("telefono")} inputMode="numeric" />
        <input className="input" placeholder="Contraseña" type="password" value={f.password} onChange={set("password")} />
        {mode === "register" &&
          <input className="input" placeholder='Palabra clave del asistente (ej. "hola tuali")' value={f.wake_word} onChange={set("wake_word")} />}
        {err && <div style={{ color: "var(--accent)", fontSize: ".85em", marginBottom: 8 }}>{err}</div>}
        <button className="btn btn-primary" onClick={submit}>{mode === "login" ? "Entrar" : "Registrarme"}</button>
        <div className="toggle-auth">
          {mode === "login" ? "¿No tienes cuenta?" : "¿Ya tienes cuenta?"}{" "}
          <button onClick={() => setMode(mode === "login" ? "register" : "login")}>
            {mode === "login" ? "Crear cuenta" : "Inicia sesión"}
          </button>
        </div>
        {mode === "login" && <div style={{ fontSize: ".72em", color: "var(--muted)", marginTop: 10, textAlign: "center" }}>
          Demo: 5211111111 / demo1234 (Fernanda) · 5212222222 (Raúl)
        </div>}
      </div>

      {/* Asistente disponible desde el onboarding */}
      <button className="assistant-fab" onClick={() => setHelp(true)} aria-label="Ayuda"><Bot size={28} /></button>
      {help && (
        <div className="assistant-panel">
          <div className="assistant-head"><Bot size={24} /><h3>Asistente Tuali</h3>
            <button onClick={() => setHelp(false)} aria-label="Cerrar"><X size={20} /></button></div>
          <div className="chat">
            <div className="msg agent">{helpMsg}</div>
            <div style={{ marginTop: 8 }}>
              <div style={{ fontSize: ".8em", color: "var(--muted)", marginBottom: 4 }}>
                <Sparkles size={14} style={{ verticalAlign: "-2px" }} /> Dudas frecuentes:</div>
              {Object.keys(PRE_FAQ).map((q) => (
                <span key={q} className="faq-chip" onClick={() => setHelpMsg(PRE_FAQ[q])}>{q}</span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
