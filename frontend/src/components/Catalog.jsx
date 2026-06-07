import { useState } from "react";
import { ProdIcon, Plus, Minus, Home, ShoppingBasket, ClipboardList, Menu } from "./icons";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

export function ProductCard({ p }) {
  const { refreshCart } = useApp();
  const [qty, setQty] = useState(0);
  const add = async () => {
    const n = qty || 1;
    await api.cartAdd(p._id, n);
    await refreshCart();
    setQty(0);
  };
  return (
    <div className="prod-card">
      <div className="prod-thumb" style={{ background: p.color || "var(--accent)" }}>
        <ProdIcon k={p.icon} size={28} color="#fff" />
      </div>
      <div className="prod-info">
        <div className="prod-name">{p.nombre}</div>
        <div className="prod-price">${p.precio?.toFixed(2)}</div>
      </div>
      <div className="qty">
        <button onClick={() => setQty(Math.max(0, qty - 1))} aria-label="Quitar uno"><Minus size={16} /></button>
        <span style={{ minWidth: 18, textAlign: "center" }}>{qty}</span>
        <button className="add" onClick={add} aria-label="Agregar al carrito"><Plus size={16} /></button>
      </div>
    </div>
  );
}

export function BottomNav() {
  const { page, setPage } = useApp();
  const items = [
    { id: "home", label: "Inicio", Icon: Home },
    { id: "catalog", label: "Productos", Icon: ShoppingBasket },
    { id: "orders", label: "Pedidos", Icon: ClipboardList },
    { id: "menu", label: "Menú", Icon: Menu },
  ];
  return (
    <nav className="bottom-nav">
      {items.map(({ id, label, Icon }) => (
        <button key={id} className={page === id ? "active" : ""} onClick={() => setPage(id)}>
          <Icon size={22} />
          {label}
        </button>
      ))}
    </nav>
  );
}
