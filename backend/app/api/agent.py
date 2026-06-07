from fastapi import APIRouter, Depends
from ..core.db import db
from ..core.security import current_user
from ..models.schemas import AgentIn, GoalIn
from ..services import agent_engine, recommender as rec

router = APIRouter(tags=["agente"])


@router.post("/agent/message")
async def agent_message(body: AgentIn, uid: str = Depends(current_user)):
    """Punto único del agente. Recibe voz->texto o texto; responde con reply + action."""
    return await agent_engine.handle(uid, body.text)


@router.get("/agent/history")
async def agent_history(uid: str = Depends(current_user)):
    return await agent_engine.history(uid, 40)


@router.get("/agent/proactive")
async def proactive(uid: str = Depends(current_user)):
    """Mensajes proactivos: riesgo de abandono + entregas próximas. Para burbuja al entrar."""
    out = []
    risk = await rec.abandonment_risk(uid)
    if risk:
        out.append({"tipo": "riesgo_abandono", "mensaje": risk["mensaje"]})
    orders = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)])
    import time
    for o in orders:
        if o["estado"] == "en_camino":
            dias = max(int((o["eta"] - time.time()) / 86400), 0)
            out.append({"tipo": "entrega", "mensaje": f"Tu pedido {o['folio']} llega aprox. en {dias} día(s)."})
    return out


@router.get("/loyalty")
async def loyalty(uid: str = Depends(current_user)):
    return await rec.loyalty_for(uid)


@router.post("/loyalty/reto/{reto_id}/activar")
async def activar_reto(reto_id: str, uid: str = Depends(current_user)):
    l = await db.col("loyalty_points").find_one({"user": uid})
    catalog = {"r_ticket": {"id": "r_ticket", "titulo": "Sube tu ticket promedio 10%", "progreso": 0, "objetivo": 3, "puntos": 150, "activo": True},
               "r_nuevos": {"id": "r_nuevos", "titulo": "Prueba 2 categorías nuevas", "progreso": 0, "objetivo": 2, "puntos": 120, "activo": True}}
    reto = catalog.get(reto_id)
    if reto:
        await db.col("loyalty_points").update_one({"user": uid}, {"$push": {"retos": reto}})
    return await rec.loyalty_for(uid)


@router.post("/goal")
async def set_goal(body: GoalIn, uid: str = Depends(current_user)):
    meta = body.model_dump()
    await db.col("users").update_one({"_id": uid}, {"$set": {"meta": meta}})
    plan = await rec.growth_plan(uid, meta)
    return plan


@router.get("/goal/progress")
async def goal_progress(uid: str = Depends(current_user)):
    u = await db.col("users").find_one({"_id": uid})
    meta = u.get("meta")
    if not meta:
        return {"meta": None}
    ticket = await rec.avg_ticket(uid)
    l = await rec.loyalty_for(uid)
    actual = {"ventas": sum(o["total"] for o in await db.col("orders").find({"user": uid})),
              "ticket": ticket, "puntos": l["puntos"]}.get(meta["tipo"], 0)
    pct = min(round(actual / meta["valor"] * 100, 1), 100) if meta["valor"] else 0
    return {"meta": meta, "actual": round(actual, 2), "progreso_pct": pct}


@router.get("/report")
async def report(uid: str = Depends(current_user)):
    orders = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)], limit=10)
    l = await rec.loyalty_for(uid)
    return {"ticket_promedio": await rec.avg_ticket(uid), "puntos": l["puntos"],
            "dias_sin_pedir": await rec.days_since_last_order(uid),
            "movimientos": [{"folio": o["folio"], "total": o["total"], "estado": o["estado"]} for o in orders]}
