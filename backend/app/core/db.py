"""Capa de datos. Mongo Atlas real si MONGO_URI existe; si no, store en memoria.
Misma interfaz async para ambos, así el resto del código no cambia."""
from __future__ import annotations
import asyncio
import uuid
from typing import Any, Optional
from .config import settings
from .seed import seed_data


def _new_id() -> str:
    return uuid.uuid4().hex[:24]


class MemoryCollection:
    def __init__(self, docs: list[dict] | None = None):
        self._docs: list[dict] = docs or []

    async def insert_one(self, doc: dict):
        doc.setdefault("_id", _new_id())
        self._docs.append(doc)
        return type("R", (), {"inserted_id": doc["_id"]})()

    async def find_one(self, q: dict) -> Optional[dict]:
        for d in self._docs:
            if all(d.get(k) == v for k, v in q.items()):
                return d
        return None

    async def find(self, q: dict | None = None, sort: list | None = None, limit: int = 0):
        q = q or {}
        res = [d for d in self._docs if all(d.get(k) == v for k, v in q.items())]
        if sort:
            for key, direction in reversed(sort):
                res.sort(key=lambda d: d.get(key, 0), reverse=direction < 0)
        if limit:
            res = res[:limit]
        return res

    async def update_one(self, q: dict, update: dict, upsert: bool = False):
        doc = await self.find_one(q)
        if doc:
            for op, fields in update.items():
                if op == "$set":
                    doc.update(fields)
                elif op == "$push":
                    for k, v in fields.items():
                        doc.setdefault(k, []).append(v)
                elif op == "$inc":
                    for k, v in fields.items():
                        doc[k] = doc.get(k, 0) + v
            return type("R", (), {"modified_count": 1})()
        if upsert:
            new = dict(q)
            new.update(update.get("$set", {}))
            await self.insert_one(new)
        return type("R", (), {"modified_count": 0})()


class Database:
    def __init__(self):
        self._mem: dict[str, MemoryCollection] = {}
        self._mongo = None
        self.mode = "memory"

    async def connect(self):
        if settings.use_mongo:
            try:
                from motor.motor_asyncio import AsyncIOMotorClient
                client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=4000)
                await client.admin.command("ping")
                self._mongo = client[settings.MONGO_DB]
                self.mode = "atlas"
                await self._seed_mongo_if_empty()
                return
            except Exception as e:  # pragma: no cover
                print(f"[db] Atlas no disponible ({e}); usando memoria.")
        self._seed_memory()
        self.mode = "memory"

    def _seed_memory(self):
        data = seed_data()
        for name, docs in data.items():
            self._mem[name] = MemoryCollection([dict(d) for d in docs])
        for extra in ("conversations", "agent_sessions", "recommendations", "carts"):
            self._mem.setdefault(extra, MemoryCollection([]))

    async def _seed_mongo_if_empty(self):
        data = seed_data()
        for name, docs in data.items():
            if await self._mongo[name].count_documents({}) == 0 and docs:
                await self._mongo[name].insert_many([dict(d) for d in docs])

    def col(self, name: str):
        if self.mode == "atlas":
            return self._mongo[name]
        return self._mem.setdefault(name, MemoryCollection([]))


db = Database()
