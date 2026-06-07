from app.core.db import db
from app.core.config import settings
from app.api import auth, catalog, orders, agent

app = FastAPI(title=settings.APP_NAME, version="1.0.0",
              description="Agente de Crecimiento Tuali — Arca Continental")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"], allow_credentials=True)


@app.on_event("startup")
async def startup():
    await db.connect()
    print(f"[startup] DB mode={db.mode} | Vertex={'ON' if settings.use_vertex else 'LOCAL'}")


@app.get("/health")
async def health():
    return {"status": "ok", "db": db.mode, "vertex": settings.use_vertex}


app.include_router(auth.router)
app.include_router(catalog.router)
app.include_router(orders.router)
app.include_router(agent.router)
