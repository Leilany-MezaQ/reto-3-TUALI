"""Orquestador del agente. Une NLU + memoria + recomendador + flujo de confirmación.
Devuelve {reply, action, data}. `action` es una directiva que el frontend ejecuta
(navegar, agregar al carrito pendiente de confirmar, buscar, etc.)."""
from __future__ import annotations
import time
from ..core.db import db
from ..agent import nlu
from ..agent.vertex_client import vertex
from . import recommender as rec


async def _remember(uid: str, role: str, text: str, intent: str = ""):
    await db.col("conversations").insert_one(
        {"user": uid, "role": role, "text": text, "intent": intent, "ts": time.time()})


async def history(uid: str, limit: int = 12) -> list[dict]:
    msgs = await db.col("conversations").find({"user": uid}, sort=[("ts", -1)], limit=limit)
    return list(reversed(msgs))


async def _pending(uid: str) -> dict | None:
    s = await db.col("agent_sessions").find_one({"user": uid})
    return (s or {}).get("pending")


async def _set_pending(uid: str, pending: dict | None):
    await db.col("agent_sessions").update_one(
        {"user": uid}, {"$set": {"pending": pending}}, upsert=True)


def _name(p: dict) -> str:
    return p["nombre"]


async def handle(uid: str, text: str) -> dict:
    await _remember(uid, "user", text)
    intent, conf = nlu.detect_intent(text)
    pending = await _pending(uid)

    # --- Flujo de confirmación: hay acción pendiente y el usuario confirma/cancela ---
    if pending:
        if intent == "confirmar_pedido" or nlu._norm(text) in ("si", "sí", "claro", "dale", "ok", "correcto"):
            await _set_pending(uid, None)
            res = await _commit_pending(uid, pending)
            await _remember(uid, "agent", res["reply"], "confirmado")
            return res
        if any(w in nlu._norm(text) for w in ("no", "cancela", "mejor no", "espera")):
            await _set_pending(uid, None)
            r = {"reply": "Listo, cancelé esa acción. ¿Algo más?", "action": None, "data": {}}
            await _remember(uid, "agent", r["reply"], "cancelado")
            return r

    res = await _route(uid, intent, text)
    await _remember(uid, "agent", res["reply"], intent)
    return res


async def _commit_pending(uid: str, pending: dict) -> dict:
    if pending["type"] == "add_to_cart":
        await db.col("carts").update_one(
            {"user": uid}, {"$push": {"items": {"pid": pending["pid"], "qty": pending["qty"]}}}, upsert=True)
        return {"reply": f"Agregué {pending['qty']} de {pending['nombre']} a tu carrito. "
                         "Puedes seguir pidiendo o ir a tu carrito para finalizar.",
                "action": {"type": "cart_updated"}, "data": {"pid": pending["pid"], "qty": pending["qty"]}}
    if pending["type"] == "repeat_order":
        for it in pending["items"]:
            await db.col("carts").update_one(
                {"user": uid}, {"$push": {"items": it}}, upsert=True)
        return {"reply": "Repetí tu último pedido en el carrito. Revísalo y confírmalo cuando quieras.",
                "action": {"type": "cart_updated"}, "data": {}}
    return {"reply": "Acción confirmada.", "action": None, "data": {}}


async def _natural(uid: str, base_reply: str, context: str) -> str:
    """Si Vertex está activo, redacta más natural respetando el system prompt; si no, usa plantilla."""
    gen = vertex.generate(
        f"Contexto verificado del sistema (NO inventes nada fuera de esto):\n{context}\n\n"
        f"Redacta una respuesta breve, cálida y en español simple basada SOLO en ese contexto. "
        f"Borrador: {base_reply}",
        history=await history(uid, 6))
    return gen or base_reply


async def _route(uid: str, intent: str, text: str) -> dict:
    user = await db.col("users").find_one({"_id": uid})

    if intent == "saludo":
        return {"reply": f"¡Hola {user['nombre'].split()[0]}! Soy tu asistente Tuali. "
                         "Puedo ayudarte a hacer pedidos, ver promociones, cuidar tu inventario y "
                         "alcanzar tus metas de venta. ¿Qué necesitas?", "action": None, "data": {}}

    if intent in ("ayuda",):
        return {"reply": "Puedo: hacer pedidos por ti (siempre te pido confirmar), recomendarte qué surtir, "
                         "mostrarte promociones y cupones, avisarte de entregas, llevar tus puntos Gana y "
                         "armarte un plan para vender más. Dime, por ejemplo: 'agrega 3 cocas de 2 litros'.",
                "action": None, "data": {}}

    if intent == "navegar":
        target = nlu.extract_nav_target(text)
        if target:
            return {"reply": f"Te llevo a {target}.", "action": {"type": "navigate", "to": target}, "data": {}}
        return {"reply": "¿A qué sección quieres ir? Inicio, Productos, Pedidos, Gana o Soporte.", "action": None, "data": {}}

    if intent == "buscar":
        # quita la palabra 'busca/buscar' y deja el término
        q = nlu._norm(text)
        for w in ("buscar", "busca", "busqueda", "encuentra", "encontrar", "me"):
            q = q.replace(w, "")
        q = q.strip()
        return {"reply": f"Buscando '{q}'.", "action": {"type": "search", "query": q, "to": "catalog"}, "data": {}}

    if intent == "agregar_carrito":
        pid = nlu.extract_product(text)
        qty = nlu.extract_qty(text)
        if not pid:
            return {"reply": "¿Qué producto quieres agregar? Por ejemplo: 'agrega 3 Coca-Cola de 2 litros'.",
                    "action": None, "data": {}}
        p = await db.col("products").find_one({"_id": pid})
        await _set_pending(uid, {"type": "add_to_cart", "pid": pid, "qty": qty, "nombre": _name(p)})
        return {"reply": f"Voy a agregar {qty} de {_name(p)} (${p['precio']} c/paquete). "
                         "¿Confirmas? Di 'sí' para agregarlo o 'no' para cancelar.",
                "action": {"type": "confirm", "summary": f"{qty} × {_name(p)}"}, "data": {"pid": pid, "qty": qty}}

    if intent == "repetir_pedido":
        orders = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)], limit=1)
        if not orders:
            return {"reply": "Aún no tienes pedidos para repetir.", "action": None, "data": {}}
        items = orders[0]["items"]
        await _set_pending(uid, {"type": "repeat_order", "items": items})
        partes = []
        for it in items:
            p = await db.col("products").find_one({"_id": it["pid"]})
            partes.append(f"{it['qty']}× {p['nombre']}")
        detalle = ", ".join(partes)
        return {"reply": f"Tu último pedido fue: {detalle}. ¿Lo vuelvo a surtir? Di 'sí' o 'no'.",
                "action": {"type": "confirm", "summary": detalle}, "data": {}}

    if intent in ("pedido_sugerido", "recomendacion"):
        top = await rec.top_rotation_products(limit=3)
        restock = await rec.restock_recommendations(uid)
        lines = [f"- {p['nombre']} (se vende bien, ~${p['precio']})" for p in top]
        if restock:
            lines += [f"- {r['producto']['nombre']}: {r['razon']}" for r in restock]
        return {"reply": "Esto te conviene pedir ahora:\n" + "\n".join(lines),
                "action": {"type": "show_recommendations"},
                "data": {"sugeridos": [p["_id"] for p in top], "restock": [r["producto"]["_id"] for r in restock]}}

    if intent in ("inventario_riesgo",):
        restock = await rec.restock_recommendations(uid)
        if not restock:
            return {"reply": "Por ahora tu inventario se ve bien según tus pedidos recientes.", "action": None, "data": {}}
        lines = [f"- {r['producto']['nombre']}: {r['razon']}" for r in restock]
        return {"reply": "Cuida tu stock. Te recomiendo surtir:\n" + "\n".join(lines),
                "action": {"type": "show_recommendations"}, "data": {"restock": [r["producto"]["_id"] for r in restock]}}

    if intent == "promociones":
        promos = await rec.active_promos_for_user(uid)
        if not promos:
            return {"reply": "No tengo promociones activas en este momento.", "action": None, "data": {}}
        lines = [f"- {p['titulo']}: {p['mecanica']} ({p['descuento_pct']}% menos)" for p in promos]
        return {"reply": "Promociones activas que te ayudan a vender más:\n" + "\n".join(lines),
                "action": {"type": "navigate", "to": "catalog"}, "data": {"promos": [p["_id"] for p in promos]}}

    if intent == "cupones":
        cps = await rec.available_coupons(uid)
        if not cps:
            return {"reply": "No tengo cupones disponibles para ti ahora.", "action": None, "data": {}}
        lines = [f"- {c['codigo']}: {c['desc']}" for c in cps]
        return {"reply": "Tienes estos cupones para aprovechar:\n" + "\n".join(lines),
                "action": {"type": "show_coupons"}, "data": {"cupones": [c["_id"] for c in cps]}}

    if intent == "estado_pedido":
        orders = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)])
        activos = [o for o in orders if o["estado"] != "entregado"]
        if not activos:
            return {"reply": "No tienes pedidos en tránsito. Tu último pedido ya fue entregado.",
                    "action": {"type": "navigate", "to": "orders"}, "data": {}}
        o = activos[0]
        eta_dias = max(int((o["eta"] - time.time()) / DAY), 0) if (DAY := 86400) else 0
        estado_txt = {"colocado": "colocado", "confirmado": "confirmado",
                      "en_camino": "en camino", "entregado": "entregado"}.get(o["estado"], o["estado"])
        return {"reply": f"Tu pedido {o['folio']} está {estado_txt}. "
                         f"Llegada aproximada en {eta_dias} día(s). Te aviso si hay cambios.",
                "action": {"type": "navigate", "to": "orders"}, "data": {"folio": o["folio"]}}

    if intent == "puntos":
        l = await rec.loyalty_for(uid)
        return {"reply": f"Tienes {l['puntos']} puntos Gana con Tuali. Cada $20 en compras = 1 punto. "
                         "¿Quieres que te arme un plan para llegar a una meta de puntos?",
                "action": {"type": "navigate", "to": "gana"}, "data": {"puntos": l["puntos"]}}

    if intent == "retos":
        l = await rec.loyalty_for(uid)
        if not l.get("retos"):
            return {"reply": "Ahora no tienes retos activos. Puedo activarte uno para ganar puntos extra.",
                    "action": {"type": "navigate", "to": "gana"}, "data": {}}
        r = l["retos"][0]
        return {"reply": f"Reto activo: {r['titulo']} — vas {r['progreso']}/{r['objetivo']} ({r['puntos']} pts).",
                "action": {"type": "navigate", "to": "gana"}, "data": {}}

    if intent in ("definir_meta", "ver_meta"):
        return {"reply": "Para crecer, dime tu meta: ¿quieres subir tus ventas, aumentar tu ticket promedio "
                         "o juntar más puntos? Dame el número y el plazo y te armo el plan.",
                "action": {"type": "open_goal"}, "data": {"ticket_actual": await rec.avg_ticket(uid)}}

    if intent == "reporte":
        orders = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)], limit=5)
        l = await rec.loyalty_for(uid)
        ticket = await rec.avg_ticket(uid)
        lines = [f"- {o['folio']}: ${o['total']} ({o['estado']})" for o in orders]
        return {"reply": (f"Resumen de tu negocio:\nTicket promedio: ${ticket}\nPuntos: {l['puntos']}\n"
                          "Últimos movimientos:\n" + "\n".join(lines)),
                "action": {"type": "navigate", "to": "orders"}, "data": {}}

    if intent == "riesgo_abandono":
        risk = await rec.abandonment_risk(uid)
        if risk:
            return {"reply": risk["mensaje"] + " ¿Quieres que te arme un pedido sugerido?",
                    "action": {"type": "show_recommendations"}, "data": risk}
        return {"reply": "Vas bien con tu ritmo de pedidos, sin riesgo de quedarte sin producto.",
                "action": None, "data": {}}

    if intent in ("ver_carrito",):
        cart = await db.col("carts").find_one({"user": uid})
        items = (cart or {}).get("items", [])
        return {"reply": f"Tienes {len(items)} renglón(es) en tu carrito." if items else "Tu carrito está vacío.",
                "action": {"type": "navigate", "to": "cart"}, "data": {}}

    if intent == "soporte":
        return {"reply": "Lamento el problema. Cuéntame qué pasó y abro un ticket con seguimiento. "
                         "Si no puedo resolverlo de inmediato, lo escalo con un asesor humano.",
                "action": {"type": "navigate", "to": "support"}, "data": {}}

    if intent == "despedida":
        return {"reply": "¡Va! Aquí estaré cuando me necesites para hacer crecer tu negocio.", "action": None, "data": {}}

    # Regla absoluta #1: si no entendió claramente, pide repetición (no inventa).
    return {"reply": "No te entendí bien. ¿Me lo repites con otras palabras? "
                     "Por ejemplo: 'agrega 3 Coca-Cola de 2 litros' o 'cómo voy con mis puntos'.",
            "action": None, "data": {}}
