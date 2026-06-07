import { useEffect, useState } from "react";
import SearchBar from "../components/SearchBar";
import { ProductCard } from "../components/Catalog";
import { CatIcon, Tag, ChevronDown } from "../components/icons";
import { api } from "../services/api";
import { useApp } from "../context/AppContext";

export default function Home() {
  const { user, setPage, setSearchQuery } = useApp();
  const [cats, setCats] = useState([]);
  const [best, setBest] = useState([]);
  const [promo, setPromo] = useState(null);

  useEffect(() => {
    api.categories().then(setCats).catch(() => {});
    api.bestsellers().then(setBest).catch(() => {});
    api.promotions().then((p) => setPromo(p[0])).catch(() => {});
  }, []);

  return (
    <>
      <div className="header">
        <div className="pos-row">
          <div>
            <div className="pos-label">Punto de venta</div>
            <div className="pos-name">{user?.negocio || "Mi negocio"} <ChevronDown size={16} /></div>
          </div>
        </div>
        <SearchBar />
      </div>

      <div className="cat-grid">
        {cats.slice(0, 8).map((c) => (
          <div key={c} className="cat-item" onClick={() => { setSearchQuery(""); setPage("catalog"); }}>
            <CatIcon name={c} size={26} color="var(--accent)" />
            <span>{c}</span>
          </div>
        ))}
      </div>

      {promo && (
        <div className="promo-banner">
          <Tag size={28} />
          <div>
            <span className="tag"><Tag size={12} /> Promo</span>
            <div style={{ fontWeight: 800, marginTop: 6 }}>{promo.titulo}</div>
            <div style={{ fontSize: ".85em", opacity: .9 }}>{promo.mecanica}</div>
          </div>
        </div>
      )}

      <div className="section-title"><h3>Se venden bien</h3>
        <button className="link" onClick={() => setPage("catalog")}>Ver todos</button></div>
      <div className="prod-list">
        {best.map((p) => <ProductCard key={p._id} p={p} />)}
      </div>
    </>
  );
}
