"""NLU local determinista: detecta intent + entidades en lenguaje coloquial mexicano.
Funciona sin Vertex y sirve como fallback / clasificador rápido. Cubre 30+ intents."""
from __future__ import annotations
import re
import unicodedata

PRODUCT_ALIASES = {
    "p_coca2l": ["coca de 2", "coca 2l", "coca cola 2", "coca de dos", "cocas de 2", "coca grande"],
    "p_coca600": ["coca 600", "coca de 600", "coca chica", "coca cola"],
    "p_fanta": ["fanta", "naranja"],
    "p_sprite": ["sprite"],
    "p_ciel": ["ciel", "agua", "agua ciel"],
    "p_pwrade": ["powerade", "power ade", "deportiva"],
    "p_valle": ["del valle", "jugo", "durazno"],
    "p_fuze": ["fuze", "fuze tea", "te", "té"],
    "p_monster": ["monster", "energetica", "energetico", "energia"],
    "p_topo": ["topo chico", "topo", "agua mineral"],
}

NUM_WORDS = {"un": 1, "una": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5,
             "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "doce": 12, "veinte": 20}


def _norm(t: str) -> str:
    t = t.lower().strip()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t)


def extract_qty(text: str) -> int:
    m = re.search(r"\b(\d{1,3})\b", text)
    if m:
        return int(m.group(1))
    for w, n in NUM_WORDS.items():
        if re.search(rf"\b{w}\b", text):
            return n
    return 1


def extract_product(text: str) -> str | None:
    t = _norm(text)
    best = None
    best_len = 0
    for pid, aliases in PRODUCT_ALIASES.items():
        for a in aliases:
            if a in t and len(a) > best_len:
                best, best_len = pid, len(a)
    return best


# (intent, [patrones]) — orden importa: lo más específico primero.
INTENT_RULES: list[tuple[str, list[str]]] = [
    ("agregar_carrito", [r"\bagrega(r|me)?\b", r"\bpon(me|er)?\b", r"\bquiero (pedir|comprar)\b", r"\banade", r"\becha(le|me)?\b", r"\bmete(le|me)?\b"]),
    ("vaciar_carrito", [r"vacia.*carrito", r"borra.*carrito", r"quita todo"]),
    ("ver_carrito", [r"\bcarrito\b", r"que tengo", r"mi carrito", r"que llevo"]),
    ("confirmar_pedido", [r"\bconfirm(ar|a|o)\b", r"si,? procede", r"hazlo", r"esta bien manda", r"si manda"]),
    ("repetir_pedido", [r"vuelve a surtir", r"surte lo de siempre", r"mismo pedido", r"como siempre", r"repite.*pedido"]),
    ("pedido_sugerido", [r"que me sugieres", r"pedido sugerido", r"que pido", r"que me recomiendas pedir"]),
    ("estado_pedido", [r"mi pedido", r"donde va", r"ya llego", r"fecha de entrega", r"cuando llega", r"estado.*pedido", r"rastrea"]),
    ("recomendacion", [r"recomi", r"que me conviene", r"que se vende", r"mas vendido", r"que deberia"]),
    ("promociones", [r"promo", r"oferta", r"descuento", r"que hay en oferta"]),
    ("cupones", [r"cupon", r"codigo de descuento", r"tengo algun cupon"]),
    ("inventario_riesgo", [r"se me acaba", r"no tengo", r"se acabo", r"surtir", r"stock", r"reponer", r"inventario"]),
    ("puntos", [r"puntos", r"gana con tuali", r"cuantos puntos", r"recompensas"]),
    ("retos", [r"\breto\b", r"\bretos\b"]),
    ("canjear", [r"canje", r"canjear", r"cambiar puntos"]),
    ("definir_meta", [r"meta", r"objetivo", r"quiero vender mas", r"quiero crecer", r"subir.*ventas", r"ticket promedio"]),
    ("ver_meta", [r"como voy", r"mi avance", r"mi meta", r"cuanto me falta"]),
    ("reporte", [r"reporte", r"ultimos movimientos", r"resumen", r"como va mi negocio"]),
    ("navegar", [r"\bir a\b", r"\bllevame a\b", r"\babre\b", r"ve a\b", r"muestrame (la|el|los|las)?\s?(pedidos|productos|inicio|cuenta|gana|soporte|puntos)"]),
    ("buscar", [r"\bbusca(r|me)?\b", r"\bencuentra\b"]),
    ("riesgo_abandono", [r"no he pedido", r"tiempo sin pedir", r"deje de pedir"]),
    ("soporte", [r"problema", r"ayuda con", r"no funciona", r"reclamo", r"error", r"falla"]),
    ("saludo", [r"^hola", r"buenos dias", r"buenas tardes", r"que tal", r"hey tuali"]),
    ("despedida", [r"adios", r"gracias.*nada mas", r"hasta luego", r"bye"]),
    ("ayuda", [r"que puedes hacer", r"como funciona", r"que sabes hacer", r"\bayuda\b"]),
]


def detect_intent(text: str) -> tuple[str, float]:
    t = _norm(text)
    for intent, patterns in INTENT_RULES:
        for p in patterns:
            if re.search(p, t):
                return intent, 0.9
    return "fallback", 0.3


NAV_TARGETS = {
    "pedidos": "orders", "pedido": "orders",
    "productos": "catalog", "producto": "catalog", "catalogo": "catalog",
    "inicio": "home", "home": "home", "principal": "home",
    "cuenta": "account", "mi cuenta": "account",
    "gana": "gana", "puntos": "gana", "recompensas": "gana",
    "soporte": "support", "ayuda": "support",
    "carrito": "cart",
}


def extract_nav_target(text: str) -> str | None:
    t = _norm(text)
    for k, v in NAV_TARGETS.items():
        if k in t:
            return v
    return None
