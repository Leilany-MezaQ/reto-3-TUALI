import { useEffect, useState } from "react";
import { api } from "../services/api";
import { Trophy, Target, Gift, Sparkles } from "../components/icons";

const RETOS_CATALOGO = [
  { id: "r_ticket", titulo: "Sube tu ticket promedio 10%", objetivo: 3, puntos: 150 },
  { id: "r_nuevos", titulo: "Prueba 2 categorías nuevas", objetivo: 2, puntos: 120 },
];

export default function Gana() {
  const [loy, setLoy] = useState(null);
  const [plan, setPlan] = useState(null);
  const [prog, setProg] = useState(null);
  const [tipo, setTipo] = useState("ventas");
  const [valor, setValor] = useState("");
  const [plazo, setPlazo] = useState("30");
  const [busy, setBusy] = useState(false);

  const load = async () => {
    setLoy(await api.loyalty());
    try { setProg(await api.goalProgress()); } catch (_) {}
  };
  useEffect(() => { load(); }, []);

  const activar = async (id) => { setLoy(await api.activarReto(id)); };

  const crearMeta = async () => {
    if (!valor) return;
    setBusy(true);
    try {
      const p = await api.setGoal({ tipo, valor: Number(valor), plazo_dias: Number(plazo) });
      setPlan(p);
      setProg(await api.goalProgress());
    } finally { setBusy(false); }
  };

  const retosActivos = loy?.retos || [];
  const activosIds = new Set(retosActivos.map((r) => r.id));
  const disponibles = RETOS_CATALOGO.filter((r) => !activosIds.has(r.id));

  return (
    <div className="page">
      <div className="points-hero">
        <Trophy size={28} />
        <div>
          <div className="points-num">{loy?.puntos ?? "—"}</div>
          <div className="points-lbl">puntos Tuali</div>
        </div>
      </div>

      <section className="sec">
        <h3 className="sec-title"><Target size={18} /> Define tu meta</h3>
        <p className="sec-sub">El asistente arma un plan con promos, cupones y productos de alta rotación.</p>
        <div className="goal-form">
          <div className="seg">
            {["ventas", "ticket", "puntos"].map((t) => (
              <button key={t} className={`seg-btn ${tipo === t ? "on" : ""}`} onClick={() => setTipo(t)}>
                {t === "ventas" ? "Ventas" : t === "ticket" ? "Ticket prom." : "Puntos"}
              </button>
            ))}
          </div>
          <div className="goal-row">
            <input className="inp" type="number" inputMode="numeric" placeholder={tipo === "puntos" ? "Puntos meta" : "Monto $"} value={valor} onChange={(e) => setValor(e.target.value)} />
            <input className="inp inp-sm" type="number" inputMode="numeric" placeholder="Días" value={plazo} onChange={(e) => setPlazo(e.target.value)} />
          </div>
          <button className="btn-primary" disabled={busy} onClick={crearMeta}>Generar plan</button>
        </div>

        {prog?.meta && (
          <div className="goal-prog">
            <div className="goal-prog-head">
              <span>Avance: {prog.tipo === "puntos" || prog.meta.tipo === "puntos" ? `${prog.actual} pts` : `$${prog.actual}`}</span>
              <span>{prog.progreso_pct}%</span>
            </div>
            <div className="bar"><div className="bar-fill" style={{ width: `${prog.progreso_pct}%` }} /></div>
          </div>
        )}

        {plan && (
          <div className="plan">
            <h4 className="plan-title"><Sparkles size={16} /> Plan sugerido</h4>
            {plan.acciones.map((a, i) => (
              <div key={i} className="plan-item">
                <div className="plan-acc">{a.accion}</div>
                <div className="plan-det">{a.detalle}</div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="sec">
        <h3 className="sec-title"><Trophy size={18} /> Retos activos</h3>
        {retosActivos.length === 0 && <p className="sec-sub">Aún no tienes retos activos.</p>}
        {retosActivos.map((r) => (
          <div key={r.id} className="reto">
            <div className="reto-top">
              <span>{r.titulo}</span>
              <span className="reto-pts">+{r.puntos} pts</span>
            </div>
            <div className="bar"><div className="bar-fill" style={{ width: `${Math.min((r.progreso / r.objetivo) * 100, 100)}%` }} /></div>
            <div className="reto-sub">{r.progreso}/{r.objetivo}</div>
          </div>
        ))}
      </section>

      {disponibles.length > 0 && (
        <section className="sec">
          <h3 className="sec-title"><Gift size={18} /> Retos disponibles</h3>
          {disponibles.map((r) => (
            <div key={r.id} className="reto">
              <div className="reto-top">
                <span>{r.titulo}</span>
                <span className="reto-pts">+{r.puntos} pts</span>
              </div>
              <button className="btn-outline" onClick={() => activar(r.id)}>Activar reto</button>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
