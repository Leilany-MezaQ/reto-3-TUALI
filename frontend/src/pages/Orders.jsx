import { useEffect, useState } from "react";
import { Truck, CheckCircle2, Package, ClipboardList } from "../components/icons";
import { api } from "../services/api";

const STEPS = ["colocado", "confirmado", "en_camino", "entregado"];
const LABEL = { colocado: "Colocado", confirmado: "Confirmado", en_camino: "En camino", entregado: "Entregado" };

export default function Orders() {
  const [orders, setOrders] = useState([]);
  useEffect(() => { api.orders().then(setOrders).catch(() => {}); }, []);

  return (
    <>
      <div className="header"><div className="pos-name"><ClipboardList size={20} /> Mis pedidos</div></div>
      {orders.length === 0 && <div className="empty">Aún no tienes pedidos.</div>}
      {orders.map((o) => {
        const idx = STEPS.indexOf(o.estado);
        return (
          <div key={o._id || o.folio} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div style={{ fontWeight: 700 }}>No. {o.folio}</div>
              <span className={`badge ${o.estado}`}>{LABEL[o.estado]}</span>
            </div>
            <div style={{ color: "var(--muted)", fontSize: ".85em", margin: "4px 0 8px" }}>
              {o.items?.length} producto(s) · ${o.total?.toFixed(2)}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              {STEPS.map((s, i) => (
                <div key={s} style={{ flex: 1, textAlign: "center", opacity: i <= idx ? 1 : .35 }}>
                  {s === "entregado" ? <CheckCircle2 size={18} color="var(--promo)" />
                    : s === "en_camino" ? <Truck size={18} color="var(--accent)" />
                    : <Package size={18} color="var(--muted)" />}
                  <div style={{ fontSize: ".62em" }}>{LABEL[s]}</div>
                </div>
              ))}
            </div>
            {o.estado !== "entregado" && (
              <div style={{ fontSize: ".82em", color: "var(--accent)", marginTop: 8 }}>
                Entrega aproximada en {o.eta_dias} día(s)
              </div>
            )}
          </div>
        );
      })}
    </>
  );
}
