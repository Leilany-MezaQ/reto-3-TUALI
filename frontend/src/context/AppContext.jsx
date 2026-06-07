import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { api } from "../services/api";

const AppCtx = createContext(null);
export const useApp = () => useContext(AppCtx);

export function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  const [page, setPage] = useState("home");
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [assistantOpen, setAssistantOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [acc, setAcc] = useState({ fontSize: "normal", lineHeight: "normal", daltonismo: "off", altoContraste: false });
  const [booted, setBooted] = useState(false);

  // Aplica accesibilidad al <html> via data-attrs (lee tuali.css)
  useEffect(() => {
    const el = document.documentElement;
    el.dataset.font = acc.fontSize;
    el.dataset.line = acc.lineHeight;
    el.dataset.cvd = acc.daltonismo === "off" ? "" : acc.daltonismo;
    el.dataset.contrast = acc.altoContraste ? "on" : "";
  }, [acc]);

  const refreshCart = useCallback(async () => {
    try { setCart(await api.cart()); } catch (_) {}
  }, []);

  const bootSession = useCallback(async (u) => {
    setUser(u);
    if (u?.accesibilidad) setAcc(u.accesibilidad);
    await refreshCart();
  }, [refreshCart]);

  // sesión persistida
  useEffect(() => {
    (async () => {
      const t = localStorage.getItem("tuali_token");
      if (t) { try { await bootSession(await api.me()); } catch (_) { localStorage.removeItem("tuali_token"); } }
      setBooted(true);
    })();
  }, [bootSession]);

  const login = async (telefono, password) => {
    const { token, user } = await api.login(telefono, password);
    localStorage.setItem("tuali_token", token);
    await bootSession(user);
  };
  const register = async (body) => {
    const { token, user } = await api.register(body);
    localStorage.setItem("tuali_token", token);
    await bootSession(user);
  };
  const logout = () => { localStorage.removeItem("tuali_token"); setUser(null); setAssistantOpen(false); setPage("home"); };

  const updateAcc = async (patch) => {
    const next = { ...acc, ...patch };
    setAcc(next);
    try { await api.setAccessibility(patch); } catch (_) {}
  };

  const navigate = (to) => { if (to === "cart") setPage("cart"); else setPage(to); };
  const searchAndGo = (q) => { setSearchQuery(q); setPage("catalog"); };

  return (
    <AppCtx.Provider value={{
      user, booted, page, setPage, navigate,
      cart, refreshCart,
      assistantOpen, setAssistantOpen,
      searchQuery, setSearchQuery, searchAndGo,
      acc, updateAcc,
      login, register, logout,
    }}>
      {children}
    </AppCtx.Provider>
  );
}
