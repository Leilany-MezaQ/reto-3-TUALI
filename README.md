# Tuali Growth Agent

Agente de crecimiento por voz para tenderos (contexto Arca Continental / Coca-Cola).
Asistente que surte pedidos, recomienda productos y promociones, y ayuda a definir y alcanzar metas de negocio.

**Corre sin nube para demo**: base de datos en memoria + motor de lenguaje local. No necesitas cuenta de Google ni MongoDB para probarlo.

---

## Credenciales de prueba

| Teléfono     | Contraseña   | Usuario  |
|--------------|--------------|----------|
| 8110000001   | fernanda123  | Fernanda |
| 8110000002   | raul123      | Raúl     |
| 8110000003   | rosario123   | Rosario  |

---

# CÓMO CORRERLO

Hay dos caminos. **El más fácil es Docker (Opción A)**: un solo comando. Si no tienes Docker, usa la Opción B (manual).

---

## OPCIÓN A — Docker (recomendada, 1 comando)

**Requisito:** tener instalado **Docker Desktop** (https://www.docker.com/products/docker-desktop/). Ábrelo y espera a que diga "running".

1. Abre una terminal **en la carpeta del proyecto** (la que tiene el archivo `docker-compose.yml`).
2. Ejecuta:
   ```bash
   docker compose up --build
   ```
3. Espera 1–3 min la primera vez (descarga e instala todo). Cuando veas que el backend imprime
   `[startup] DB mode=memory | Vertex=LOCAL`, ya está listo.
4. Abre el navegador en: **http://localhost:8080**
5. Inicia sesión con cualquiera de las credenciales de arriba.

Para detenerlo: `Ctrl + C` en la terminal, o `docker compose down`.

---

## OPCIÓN B — Manual (sin Docker)

Necesitas **dos terminales abiertas al mismo tiempo**: una para el backend (Python) y otra para el frontend (Node).

### Requisitos previos
- **Python 3.10 o superior** — https://www.python.org/downloads/
  > IMPORTANTE en Windows: en el instalador **marca la casilla "Add python.exe to PATH"** antes de dar Install.
- **Node.js 18 o superior** — https://nodejs.org (descarga la versión LTS).

Verifica que quedaron instalados (cierra y reabre la terminal después de instalar):
```bash
python --version      # debe imprimir 3.10+   (en Windows prueba también:  py --version)
node --version        # debe imprimir v18+
```

---

### TERMINAL 1 — Backend (Python / FastAPI)

1. Entra a la carpeta `backend`:
   ```bash
   cd backend
   ```
2. (Recomendado) crea un entorno virtual:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   > Si sale error "ejecución de scripts deshabilitada", corre primero:
   > `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

   **Mac / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Instala dependencias:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Arranca el servidor:
   ```bash
   python -m uvicorn main:app --reload
   ```
5. Cuando veas `[startup] DB mode=memory | Vertex=LOCAL` el backend está corriendo en
   **http://localhost:8000**. Déjalo abierto.

> Tip: para confirmar que vive, abre http://localhost:8000/health → debe responder `{"status":"ok",...}`.

#### Si en Windows dice "Python no se encontró" o te manda a la Microsoft Store
1. Prueba con `py` en lugar de `python`:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   py -m pip install -r requirements.txt
   py -m uvicorn main:app --reload
   ```
2. Si `py` tampoco existe, no hay Python instalado. Instálalo:
   ```powershell
   winget install Python.Python.3.12
   ```
   Cierra y reabre PowerShell y repite el paso 1.
3. Apaga el alias falso de la Store: **Configuración > Aplicaciones > Configuración avanzada de aplicaciones > Alias de ejecución de aplicaciones** → apaga `python.exe` y `python3.exe`.

---

### TERMINAL 2 — Frontend (React / Vite)

1. Abre **otra** terminal y entra a la carpeta `frontend`:
   ```bash
   cd frontend
   ```
2. Instala dependencias (solo la primera vez):
   ```bash
   npm install
   ```
3. Arranca:
   ```bash
   npm run dev
   ```
4. Abre el navegador en la dirección que imprime (normalmente **http://localhost:5173**).
5. Inicia sesión con las credenciales de prueba.

> El frontend ya está configurado para hablarle al backend en el puerto 8000 automáticamente
> (proxy en `vite.config.js`). No tienes que configurar nada.

---

# CÓMO PROBAR EL AGENTE (lo importante para el concurso)

1. Entra con **8110000001 / fernanda123**.
2. Verás la pantalla de inicio estilo Tuali (rojo, navegación inferior, productos).
3. Toca la **burbuja del asistente** (esquina inferior). Puedes escribir o hablar.
4. **Por voz** (requiere Chrome + permitir micrófono): toca el micrófono y di, por ejemplo:
   - "agrégame tres cocas de 2 litros" → el agente confirma → di "sí" → se agrega al carrito.
   - "qué promociones hay"
   - "cuántos puntos tengo"
   - "quiero vender más" → te lleva a definir una meta y te arma un plan.
   - "se me acaba la coca" → te recomienda qué resurtir.
   - "llévame a pedidos" → navega por voz.
5. **Palabra clave**: activa el botón "Palabra clave" y di **"hola tuali"** para abrir el asistente con la voz.

> NOTA sobre la voz: el reconocimiento de voz usa la API del navegador. Funciona en **Google Chrome**
> (de escritorio) dando permiso al micrófono. No funciona en Safari de iPhone. Si no tienes micrófono,
> todo se puede hacer **escribiendo** en el asistente.

---

# (Opcional) Conectar a la nube real: MongoDB Atlas + Vertex AI

El proyecto funciona sin esto. Para producción, copia `.env.example` a `.env` y llena:

- **MongoDB Atlas:** `MONGO_URI=mongodb+srv://...` → guarda los datos de verdad en vez de memoria.
- **Vertex AI (Gemini):** `GCP_PROJECT=tu-proyecto` y `GOOGLE_APPLICATION_CREDENTIALS=ruta/al/service-account.json`
  → usa el modelo de Google en vez del motor local.

Si falta cualquiera de esas variables, el sistema usa automáticamente el modo local (memoria + reglas).
La configuración del agente de Vertex (prompt del sistema y herramientas) está en `vertex/agent_config.json`.

---

# Estructura del proyecto
```
tuali-growth-agent/
├── docker-compose.yml      ← levanta todo con un comando
├── .env.example            ← variables para la nube (opcional)
├── backend/                ← API en Python (FastAPI)
│   ├── main.py
│   ├── requirements.txt
│   └── app/  (agente, recomendador, auth, catálogo, pedidos)
├── frontend/               ← App en React (Vite)
│   ├── package.json
│   └── src/  (páginas, asistente de voz, estilos Tuali)
└── vertex/                 ← configuración y datos del agente de IA
```

---

# Problemas comunes

- **"uvicorn no se reconoce"** → no instalaste dependencias o no usaste `python -m`. Usa `python -m uvicorn main:app --reload` (o `py -m ...` en Windows).
- **Página carga pero el login da error 500** → el backend (Terminal 1) no está corriendo. Revisa que diga `[startup] DB mode=memory`. Abre http://localhost:8000/health para confirmar.
- **"npm no se reconoce"** → falta instalar Node.js (https://nodejs.org), reinicia la terminal.
- **El micrófono no hace nada** → usa Google Chrome y acepta el permiso de micrófono; o usa el modo de escribir.
