import { useEffect } from "react";
import { ProdIcon, ShoppingCart, CheckCircle2 } from "../components/icons";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";
import { useState } from "react";

export default function Cart() {
  const { cart, refreshCart, setPage } = useApp();
  const [done, setDone] = useState(null);
  useEffect(() => { refreshCart(); }, [refreshCart]);

  const checkout = async () => {
    try { const r = await api.checkout(); setDone(r); await refreshCart(); }
    catch (e) { alert(e.message); }
  };

  if (done) return (
    <div className="empty" style={{ paddingTop: 80 }}>
      <CheckCircle2 size={64} color="var(--promo)" />
      <h2 style={{ marginTop: 12 }}>¡Pedido colocado!</h2>
      <p>Folio {done.folio} · ${done.total.toFixed(2)}</p>
      <p style={{ color: "var(--promo)", fontWeight: 700 }}>+{done.puntos_ganados} puntos Gana</p>
      <button className="btn btn-primary" style={{ marginTop: 16, maxWidth: 240 }} onClick={() => { setDone(null); setPage("orders"); }}>
        Ver mi pedido
      </button>
    </div>
  );

  return (
    <>
      <div className="header"><div className="pos-name"><ShoppingCart size={20} /> Mi carrito</div></div>
      {cart.items.length === 0 ? <div className="empty">Tu carrito está vacío. Pídele al asistente: "agrega 3 cocas de 2 litros".</div> : <>
        <div className="prod-list">
          {cart.items.map((it, i) => (
            <div key={i} className="prod-card">
              <div className="prod-thumb" style={{ background: it.color }}><ProdIcon k={it.icon} size={26} color="#fff" /></div>
              <div className="prod-info">
                <div className="prod-name">{it.nombre}</div>
                <div style={{ fontSize: ".82em", color: "var(--muted)" }}>{it.qty} × ${it.precio.toFixed(2)}</div>
              </div>
              <div className="prod-price">${it.subtotal.toFixed(2)}</div>
            </div>
          ))}
        </div>
        <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontWeight: 700 }}>Total</span>
          <span className="prod-price" style={{ fontSize: "1.3em" }}>${cart.total.toFixed(2)}</span>
        </div>
        <div style={{ padding: "0 16px", display: "flex", gap: 8 }}>
          <button className="btn btn-ghost" style={{ flex: 1 }} onClick={async () => { await api.cartClear(); await refreshCart(); }}>Vaciar</button>
          <button className="btn btn-primary" style={{ flex: 2 }} onClick={checkout}>Confirmar pedido</button>
        </div>
      </>}
    </>
  );
}
