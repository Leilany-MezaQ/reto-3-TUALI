from fastapi import APIRouter, Depends
from ..core.db import db
from ..core.security import current_user
from ..services import recommender as rec

router = APIRouter(tags=["catalogo"])


@router.get("/products")
async def products(categoria: str | None = None, q: str | None = None):
    items = await db.col("products").find({} if not categoria else {"categoria": categoria})
    if q:
        ql = q.lower()
        items = [p for p in items if ql in p["nombre"].lower() or ql in p["categoria"].lower()]
    return items


@router.get("/categories")
async def categories():
    items = await db.col("products").find({})
    return sorted({p["categoria"] for p in items})


@router.get("/promotions")
async def promotions(uid: str = Depends(current_user)):
    return await rec.active_promos_for_user(uid)


@router.get("/coupons")
async def coupons(uid: str = Depends(current_user)):
    return await rec.available_coupons(uid)


@router.get("/bestsellers")
async def bestsellers():
    return await rec.top_rotation_products(limit=4)
