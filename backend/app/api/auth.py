from fastapi import APIRouter, HTTPException, Depends
from ..core.db import db
from ..core.security import create_token, current_user
from ..models.schemas import LoginIn, RegisterIn, AccessibilityIn

router = APIRouter(prefix="/auth", tags=["auth"])


def _public(u: dict) -> dict:
    return {k: v for k, v in u.items() if k not in ("password",)}


@router.post("/login")
async def login(body: LoginIn):
    u = await db.col("users").find_one({"telefono": body.telefono})
    if not u or u["password"] != body.password:
        raise HTTPException(401, "Teléfono o contraseña incorrectos")
    return {"token": create_token(u["_id"]), "user": _public(u)}


@router.post("/register")
async def register(body: RegisterIn):
    if await db.col("users").find_one({"telefono": body.telefono}):
        raise HTTPException(409, "Ese teléfono ya está registrado")
    uid = "u_" + body.telefono[-6:]
    user = {"_id": uid, "telefono": body.telefono, "password": body.password,
            "nombre": body.nombre, "negocio": body.negocio, "rol": "Tendero",
            "credito": 3000.0, "credito_usado": 0.0, "wake_word": body.wake_word.lower(),
            "accesibilidad": {"fontSize": "normal", "lineHeight": "normal", "daltonismo": "off", "altoContraste": False},
            "meta": None}
    await db.col("users").insert_one(user)
    await db.col("loyalty_points").insert_one({"user": uid, "puntos": 0, "retos": [], "canjes": []})
    return {"token": create_token(uid), "user": _public(user)}


@router.get("/me")
async def me(uid: str = Depends(current_user)):
    u = await db.col("users").find_one({"_id": uid})
    return _public(u)


@router.put("/accessibility")
async def update_accessibility(body: AccessibilityIn, uid: str = Depends(current_user)):
    u = await db.col("users").find_one({"_id": uid})
    acc = dict(u.get("accesibilidad", {}))
    for k in ("fontSize", "lineHeight", "daltonismo", "altoContraste"):
        v = getattr(body, k)
        if v is not None:
            acc[k] = v
    upd = {"accesibilidad": acc}
    if body.wake_word:
        upd["wake_word"] = body.wake_word.lower()
    await db.col("users").update_one({"_id": uid}, {"$set": upd})
    return {"ok": True, "accesibilidad": acc, "wake_word": upd.get("wake_word", u["wake_word"])}
