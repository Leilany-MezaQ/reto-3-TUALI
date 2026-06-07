import time
from fastapi import APIRouter, Depends, HTTPException
from ..core.db import db
from ..core.security import current_user
from ..models.schemas import CartItemIn

router = APIRouter(tags=["pedidos"])
DAY = 86400


async def _enrich(items: list[dict]) -> list[dict]:
    out = []
    for it in items:
        p = await db.col("products").find_one({"_id": it["pid"]})
        if p:
            out.append({"pid": it["pid"], "qty": it["qty"], "nombre": p["nombre"],
                        "precio": p["precio"], "icon": p["icon"], "color": p["color"],
                        "subtotal": round(p["precio"] * it["qty"], 2)})
    return out


@router.get("/cart")
async def get_cart(uid: str = Depends(current_user)):
    cart = await db.col("carts").find_one({"user": uid}) or {"items": []}
    items = await _enrich(cart.get("items", []))
    return {"items": items, "total": round(sum(i["subtotal"] for i in items), 2)}


@router.post("/cart/add")
async def add_to_cart(body: CartItemIn, uid: str = Depends(current_user)):
    await db.col("carts").update_one(
        {"user": uid}, {"$push": {"items": {"pid": body.pid, "qty": body.qty}}}, upsert=True)
    return await get_cart(uid)


@router.post("/cart/clear")
async def clear_cart(uid: str = Depends(current_user)):
    await db.col("carts").update_one({"user": uid}, {"$set": {"items": []}}, upsert=True)
    return {"items": [], "total": 0}


@router.post("/cart/checkout")
async def checkout(uid: str = Depends(current_user)):
    cart = await db.col("carts").find_one({"user": uid})
    items = (cart or {}).get("items", [])
    if not items:
        raise HTTPException(400, "Carrito vacío")
    enriched = await _enrich(items)
    total = round(sum(i["subtotal"] for i in enriched), 2)
    folio = str(int(time.time()))[-10:]
    order = {"user": uid, "folio": folio, "fecha": time.time(), "items": items,
             "total": total, "estado": "colocado", "eta": time.time() + 2 * DAY}
    await db.col("orders").insert_one(order)
    # loyalty: $20 = 1 punto
    await db.col("loyalty_points").update_one(
        {"user": uid}, {"$inc": {"puntos": int(total // 20)}}, upsert=True)
    await db.col("carts").update_one({"user": uid}, {"$set": {"items": []}}, upsert=True)
    return {"folio": folio, "total": total, "puntos_ganados": int(total // 20), "estado": "colocado"}


@router.get("/orders")
async def orders(uid: str = Depends(current_user)):
    os = await db.col("orders").find({"user": uid}, sort=[("fecha", -1)])
    for o in os:
        o["items_detalle"] = await _enrich(o["items"])
        eta = o.get("eta", 0)
        o["eta_dias"] = max(int((eta - time.time()) / DAY), 0)
    return os
