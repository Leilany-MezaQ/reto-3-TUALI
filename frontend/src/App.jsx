import { useApp } from "./context/AppContext";
import { BottomNav } from "./components/Catalog";
import { AssistantBubble } from "./components/Assistant";
import Login from "./pages/Login";
import Home from "./pages/Home";
import CatalogPage from "./pages/CatalogPage";
import Orders from "./pages/Orders";
import Cart from "./pages/Cart";
import Gana from "./pages/Gana";
import Menu from "./pages/Menu";
import Support from "./pages/Support";

const PAGES = {
  home: Home,
  catalog: CatalogPage,
  orders: Orders,
  cart: Cart,
  gana: Gana,
  menu: Menu,
  support: Support,
};

export default function App() {
  const { booted, user, page } = useApp();

  if (!booted) {
    return <div className="boot"><div className="spinner" /></div>;
  }

  // Sin sesión: login (con asistente pre-auth incluido dentro de Login)
  if (!user) return <div className="app-shell"><Login /></div>;

  const Page = PAGES[page] || Home;

  return (
    <div className="app-shell">
      <main className="app-main">
        <Page />
      </main>
      <BottomNav />
      <AssistantBubble />
    </div>
  );
}
