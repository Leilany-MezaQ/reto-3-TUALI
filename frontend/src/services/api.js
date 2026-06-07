const BASE = import.meta.env.VITE_API_URL ?? "";

function authHeaders() {
  const t = localStorage.getItem("tuali_token");
  return t ? { Authorization: `Bearer ${t}` } : {};
}

async function req(path, { method = "GET", body } = {}) {
  const res = await fetch(BASE + path, {
    method,
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Error");
  }
  return res.json();
}

export const api = {
  login: (telefono, password) => req("/auth/login", { method: "POST", body: { telefono, password } }),
  register: (b) => req("/auth/register", { method: "POST", body: b }),
  me: () => req("/auth/me"),
  setAccessibility: (b) => req("/auth/accessibility", { method: "PUT", body: b }),

  products: (q) => req(`/products${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  categories: () => req("/categories"),
  bestsellers: () => req("/bestsellers"),
  promotions: () => req("/promotions"),
  coupons: () => req("/coupons"),

  cart: () => req("/cart"),
  cartAdd: (pid, qty) => req("/cart/add", { method: "POST", body: { pid, qty } }),
  cartClear: () => req("/cart/clear", { method: "POST" }),
  checkout: () => req("/cart/checkout", { method: "POST" }),
  orders: () => req("/orders"),

  agent: (text) => req("/agent/message", { method: "POST", body: { text } }),
  agentHistory: () => req("/agent/history"),
  proactive: () => req("/agent/proactive"),

  loyalty: () => req("/loyalty"),
  activarReto: (id) => req(`/loyalty/reto/${id}/activar`, { method: "POST" }),
  setGoal: (b) => req("/goal", { method: "POST", body: b }),
  goalProgress: () => req("/goal/progress"),
  report: () => req("/report"),
};
