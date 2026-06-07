import {
  Home, ShoppingBasket, ClipboardList, Menu, Search, Mic, MicOff, X, Send,
  CupSoda, Droplets, Zap, GlassWater, Wine, Leaf, CoffeeIcon, Trophy, Tag,
  Bot, Settings2, ChevronDown, Plus, Minus, ShoppingCart, Truck, CheckCircle2,
  Package, Target, Gift, LifeBuoy, User, CreditCard, Sparkles, LogOut, Volume2,
} from "lucide-react";

// iconos de producto por clave del backend
const PROD = {
  bottle: CupSoda, water: Droplets, drink: GlassWater, juice: Wine,
  tea: Leaf, energy: Zap, default: Package,
};
// iconos por categoría
const CAT = {
  Refrescos: CupSoda, Agua: Droplets, "Bebidas de fruta": Wine, Deportivas: GlassWater,
  "Bebidas con electrolitos": Zap, "Jugos y nectares": Wine, Jugos: Wine, Lácteos: GlassWater,
  Té: Leaf, Energéticos: Zap, default: Package,
};

export const ProdIcon = ({ k, ...p }) => { const I = PROD[k] || PROD.default; return <I {...p} />; };
export const CatIcon = ({ name, ...p }) => { const I = CAT[name] || CAT.default; return <I {...p} />; };

export {
  Home, ShoppingBasket, ClipboardList, Menu, Search, Mic, MicOff, X, Send,
  Trophy, Tag, Bot, Settings2, ChevronDown, Plus, Minus, ShoppingCart, Truck,
  CheckCircle2, Package, Target, Gift, LifeBuoy, User, CreditCard, Sparkles, LogOut, Volume2,
};
