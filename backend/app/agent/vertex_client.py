"""Cliente Vertex AI. Si hay credenciales GCP usa Gemini; si no, motor local de reglas.
La interfaz es la misma para que el agente no dependa de la disponibilidad de Vertex."""
from __future__ import annotations
from ..core.config import settings

SYSTEM_PROMPT = (
    "Eres el Agente de Crecimiento de Tuali (Arca Continental) para tenderos en México. "
    "Reglas ABSOLUTAS:\n"
    "1. Solo interpretas lo que el usuario dijo claramente. Si no entiendes, pides que repita.\n"
    "2. NUNCA inventas precios, fechas, stock ni promociones. Si no tienes el dato, dices 'déjame verificar' o 'no tengo ese dato disponible'.\n"
    "3. Nunca compartes información de otros clientes.\n"
    "4. Vocabulario simple y claro (que lo entienda alguien de 63 años con poca experiencia digital).\n"
    "5. Toda acción (agregar al carrito, confirmar pedido, canjear) requiere confirmación EXPLÍCITA del usuario.\n"
    "6. Tu objetivo es ayudar al tendero a: definir una meta, aumentar ventas e incrementar su ticket promedio, "
    "usando promociones, pedido sugerido, loyalty y cupones de forma unificada."
)


class VertexClient:
    def __init__(self):
        self._model = None
        self.enabled = settings.use_vertex
        if self.enabled:
            try:
                import vertexai
                from vertexai.generative_models import GenerativeModel
                vertexai.init(project=settings.GCP_PROJECT, location=settings.GCP_LOCATION)
                self._model = GenerativeModel(settings.VERTEX_MODEL, system_instruction=SYSTEM_PROMPT)
            except Exception as e:  # pragma: no cover
                print(f"[vertex] no disponible ({e}); modo local.")
                self.enabled = False

    def generate(self, prompt: str, history: list[dict] | None = None) -> str:
        """Genera texto natural. RAG/contexto se inyecta en `prompt`."""
        if self.enabled and self._model:
            try:
                contents = []
                for h in (history or [])[-8:]:
                    role = "user" if h["role"] == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": h["text"]}]})
                contents.append({"role": "user", "parts": [{"text": prompt}]})
                resp = self._model.generate_content(contents)
                return resp.text.strip()
            except Exception as e:  # pragma: no cover
                print(f"[vertex] error generación: {e}")
        return ""  # vacío -> el caller usa su plantilla local


vertex = VertexClient()
