"""Recomendador de Crecimiento. ESTE es el objetivo del reto: unificar promociones,
pedido sugerido, loyalty y cupones para que el tendero defina meta, suba ventas y
aumente su ticket promedio. Todo basado en datos reales del usuario (sin inventar)."""
from __future__ import annotations
import time
from ..core.db import db

DAY = 86400


async def _user_orders(uid: str) -> list[dict]:
    return await db.col("orders").find({"user": uid}, sort=[("fecha", -1)])


async def avg_ticket(uid: str) -> float:
    orders = await _user_orders(uid)
    if not orders:
        return 0.0
    return round(sum(o["total"] for o in orders) / len(orders), 2)


async def days_since_last_order(uid: str) -> int | None:
    orders = await _user_orders(uid)
    if not orders:
        return None
    return int((time.time() - orders[0]["fecha"]) / DAY)


async def top_rotation_products(exclude: set[str] | None = None, limit: int = 3) -> list[dict]:
    """“Se vende bien”: alta rotación en tiendas similares de la zona."""
    prods = await db.col("products").find({})
    prods = [p for p in prods if not exclude or p["_id"] not in exclude]
    prods.sort(key=lambda p: p["rotacion"], reverse=True)
    return prods[:limit]


async def restock_recommendations(uid: str) -> list[dict]:
    """Riesgo de inventario: productos que el usuario compra seguido y no ha repuesto."""
    orders = await _user_orders(uid)
    bought: dict[str, int] = {}
    last_seen: dict[str, float] = {}
    for o in orders:
        for it in o["items"]:
            bought[it["pid"]] = bought.get(it["pid"], 0) + it["qty"]
            last_seen[it["pid"]] = max(last_seen.get(it["pid"], 0), o["fecha"])
    recs = []
    for pid, total in sorted(bought.items(), key=lambda x: -x[1]):
        dias = int((time.time() - last_seen[pid]) / DAY)
        if dias >= 5:  # patrón normal de reposición superado
            p = await db.col("products").find_one({"_id": pid})
            if p:
                recs.append({"producto": p, "dias_sin_reponer": dias,
                             "razon": f"Sueles surtir {p['nombre']} cada pocos días y llevas {dias} sin reponer."})
    return recs[:3]


async def active_promos_for_user(uid: str) -> list[dict]:
    now = time.time()
    promos = await db.col("promotions").find({})
    return [p for p in promos if p["vigencia_fin"] > now]


async def available_coupons(uid: str) -> list[dict]:
    now = time.time()
    cps = await db.col("coupons").find({})
    return [c for c in cps if c["vigencia_fin"] > now and c.get("user", "all") in ("all", uid)]


async def loyalty_for(uid: str) -> dict | None:
    return await db.col("loyalty_points").find_one({"user": uid})


async def abandonment_risk(uid: str) -> dict | None:
    """Detecta inactividad vs patrón normal y arma recordatorio proactivo."""
    orders = await _user_orders(uid)
    if len(orders) < 2:
        return None
    gaps = [orders[i]["fecha"] - orders[i + 1]["fecha"] for i in range(len(orders) - 1)]
    avg_gap_days = (sum(gaps) / len(gaps)) / DAY
    last = days_since_last = int((time.time() - orders[0]["fecha"]) / DAY)
    if last > avg_gap_days * 1.5:
        restock = await restock_recommendations(uid)
        return {
            "en_riesgo": True,
            "dias_inactivo": last,
            "patron_normal_dias": round(avg_gap_days, 1),
            "recomendacion_stock": restock,
            "mensaje": (f"Notamos que no haces un pedido desde hace {last} días "
                        f"(normalmente surtes cada ~{round(avg_gap_days)}). "
                        "Tu negocio puede quedarse sin productos clave."),
        }
    return None


async def growth_plan(uid: str, meta: dict) -> dict:
    """Dada la meta del usuario, arma un plan accionable unificando todas las herramientas.
    meta = {"tipo": "ventas"|"ticket"|"puntos", "valor": float, "plazo_dias": int}"""
    tipo = meta.get("tipo", "ventas")
    valor = float(meta.get("valor", 0))
    actual_ticket = await avg_ticket(uid)
    promos = await active_promos_for_user(uid)
    coupons = await available_coupons(uid)
    top = await top_rotation_products(limit=3)
    loyalty = await loyalty_for(uid)
    acciones: list[dict] = []

    if tipo == "ticket":
        delta = max(valor - actual_ticket, 0)
        acciones.append({"accion": "Aumentar ticket promedio",
                         "detalle": f"Tu ticket promedio es ${actual_ticket}. Meta: ${valor} (+${round(delta,2)}).",
                         "impacto_mxn": round(delta, 2)})
        for p in top:
            acciones.append({"accion": "Sumar al pedido producto de alta rotación",
                             "detalle": f"{p['nombre']} se vende bien en tiendas similares (~${p['precio']}).",
                             "producto": p["_id"], "impacto_mxn": p["precio"]})
    elif tipo == "puntos":
        pts = (loyalty or {}).get("puntos", 0)
        falta = max(valor - pts, 0)
        mxn = falta * 20  # $20 = 1 punto
        acciones.append({"accion": "Alcanzar meta de puntos",
                         "detalle": f"Tienes {pts} pts, meta {int(valor)}. Te faltan {int(falta)} pts (~${mxn} en compras).",
                         "impacto_mxn": mxn})
    else:  # ventas
        acciones.append({"accion": "Meta de ventas",
                         "detalle": f"Meta de ${valor} en {meta.get('plazo_dias', 30)} días.",
                         "impacto_mxn": valor})

    for pr in promos:
        acciones.append({"accion": "Aprovechar promoción activa", "detalle": f"{pr['titulo']} — {pr['mecanica']}",
                         "promo": pr["_id"], "ahorro_pct": pr.get("descuento_pct", 0)})
    for c in coupons:
        acciones.append({"accion": "Usar cupón", "detalle": f"{c['codigo']}: {c['desc']}", "cupon": c["_id"]})

    return {"meta": meta, "ticket_actual": actual_ticket, "acciones": acciones}
