import { useEffect, useState } from "react";
import SearchBar from "../components/SearchBar";
import { ProductCard } from "../components/Catalog";
import { Tag } from "../components/icons";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

export default function CatalogPage() {
  const { searchQuery } = useApp();
  const [prods, setProds] = useState([]);
  const [promos, setPromos] = useState([]);
  const [coupons, setCoupons] = useState([]);

  useEffect(() => { api.promotions().then(setPromos).catch(() => {}); api.coupons().then(setCoupons).catch(() => {}); }, []);
  useEffect(() => {
    const t = setTimeout(() => api.products(searchQuery).then(setProds).catch(() => {}), 150);
    return () => clearTimeout(t);
  }, [searchQuery]);

  return (
    <>
      <div className="header"><SearchBar /></div>

      {!searchQuery && promos.length > 0 && <>
        <div className="section-title"><h3>Tus promos</h3></div>
        {promos.map((p) => (
          <div key={p._id} className="coupon" style={{ borderStyle: "solid", borderColor: "var(--promo)" }}>
            <div><div style={{ fontWeight: 700 }}>{p.titulo}</div>
              <div style={{ fontSize: ".82em", color: "var(--muted)" }}>{p.mecanica}</div></div>
            <span className="badge" style={{ background: "var(--promo)", color: "#fff" }}>-{p.descuento_pct}%</span>
          </div>
        ))}
      </>}

      {!searchQuery && coupons.length > 0 && <>
        <div className="section-title"><h3>Tus cupones</h3></div>
        {coupons.map((c) => (
          <div key={c._id} className="coupon">
            <div><span className="code">{c.codigo}</span>
              <div style={{ fontSize: ".82em", color: "var(--muted)" }}>{c.desc}</div></div>
            <Tag size={20} color="var(--accent)" />
          </div>
        ))}
      </>}

      <div className="section-title"><h3>{searchQuery ? `Resultados: "${searchQuery}"` : "Catálogo"}</h3></div>
      <div className="prod-list">
        {prods.length ? prods.map((p) => <ProductCard key={p._id} p={p} />)
          : <div className="empty">No encontramos productos.</div>}
      </div>
    </>
  );
}
