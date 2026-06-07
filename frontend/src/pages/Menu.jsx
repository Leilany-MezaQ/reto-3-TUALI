import { useState } from "react";
import { useApp } from "../context/AppContext";
import { User, CreditCard, Settings2, LifeBuoy, LogOut, Volume2 } from "../components/icons";

const FONTS = [["pequeno", "A-"], ["normal", "A"], ["grande", "A+"]];
const LINES = [["compacto", "Compacto"], ["normal", "Normal"], ["amplio", "Amplio"]];
const CVD = [["off", "Ninguno"], ["protan", "Protan"], ["deutan", "Deutan"], ["tritan", "Tritan"]];

export default function Menu() {
  const { user, acc, updateAcc, navigate, logout } = useApp();
  const [openAcc, setOpenAcc] = useState(false);
  const credito = (user?.credito || 0) - (user?.credito_usado || 0);

  return (
    <div className="page">
      <div className="acct">
        <div className="acct-avatar"><User size={26} /></div>
        <div>
          <div className="acct-name">{user?.nombre}</div>
          <div className="acct-biz">{user?.negocio}</div>
        </div>
      </div>

      <div className="credit-card">
        <div className="credit-row"><CreditCard size={18} /><span>Crédito disponible</span></div>
        <div className="credit-num">${credito.toLocaleString("es-MX")}</div>
        <div className="credit-sub">de ${(user?.credito || 0).toLocaleString("es-MX")} de línea</div>
      </div>

      <button className="menu-row" onClick={() => setOpenAcc((v) => !v)}>
        <Settings2 size={20} /><span>Accesibilidad</span>
      </button>

      {openAcc && (
        <div className="acc-sheet">
          <div className="acc-group">
            <label>Tamaño de letra</label>
            <div className="seg">
              {FONTS.map(([v, l]) => (
                <button key={v} className={`seg-btn ${acc.fontSize === v ? "on" : ""}`} onClick={() => updateAcc({ fontSize: v })}>{l}</button>
              ))}
            </div>
          </div>
          <div className="acc-group">
            <label>Interlineado</label>
            <div className="seg">
              {LINES.map(([v, l]) => (
                <button key={v} className={`seg-btn ${acc.lineHeight === v ? "on" : ""}`} onClick={() => updateAcc({ lineHeight: v })}>{l}</button>
              ))}
            </div>
          </div>
          <div className="acc-group">
            <label>Daltonismo</label>
            <div className="seg seg-wrap">
              {CVD.map(([v, l]) => (
                <button key={v} className={`seg-btn ${acc.daltonismo === v ? "on" : ""}`} onClick={() => updateAcc({ daltonismo: v })}>{l}</button>
              ))}
            </div>
          </div>
          <div className="acc-group acc-toggle">
            <label>Alto contraste</label>
            <button className={`switch ${acc.altoContraste ? "on" : ""}`} onClick={() => updateAcc({ altoContraste: !acc.altoContraste })}>
              <span className="knob" />
            </button>
          </div>
          <div className="acc-group acc-toggle">
            <label><Volume2 size={16} /> Palabra clave</label>
            <span className="acc-wake">"{user?.wake_word || "hola tuali"}"</span>
          </div>
        </div>
      )}

      <button className="menu-row" onClick={() => navigate("support")}>
        <LifeBuoy size={20} /><span>Soporte</span>
      </button>
      <button className="menu-row danger" onClick={logout}>
        <LogOut size={20} /><span>Cerrar sesión</span>
      </button>
    </div>
  );
}
