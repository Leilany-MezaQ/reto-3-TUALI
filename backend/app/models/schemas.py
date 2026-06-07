from pydantic import BaseModel
from typing import Optional, Any


class LoginIn(BaseModel):
    telefono: str
    password: str


class RegisterIn(BaseModel):
    telefono: str
    password: str
    nombre: str
    negocio: str
    wake_word: str = "hola tuali"


class AgentIn(BaseModel):
    text: str


class CartItemIn(BaseModel):
    pid: str
    qty: int = 1


class GoalIn(BaseModel):
    tipo: str  # ventas | ticket | puntos
    valor: float
    plazo_dias: int = 30


class AccessibilityIn(BaseModel):
    fontSize: Optional[str] = None
    lineHeight: Optional[str] = None
    daltonismo: Optional[str] = None
    altoContraste: Optional[bool] = None
    wake_word: Optional[str] = None
