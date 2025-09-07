# app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import Base, engine
from app.routers import procesos, usuarios, favoritos, sync
from app.services import secop_client  # ✅ Cliente SECOP centralizado

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Inicializar aplicación
app = FastAPI(title="API Licitaciones SECOP")

# ========================
# 📌 ENDPOINTS SECOP
# ========================

@app.get("/procesos/secop1")
async def procesos_secop1(limit: int = 10):
    """
    Consultar procesos desde SECOP I (Socrata).
    """
    try:
        return await secop_client.fetch_secop1(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error consultando SECOP I: {str(e)}")


@app.get("/procesos/secop2")
async def procesos_secop2(limit: int = 10):
    """
    Consultar procesos desde SECOP II (Socrata).
    """
    try:
        return await secop_client.fetch_secop2(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error consultando SECOP II: {str(e)}")


@app.get("/procesos/todos")
async def procesos_todos(limit: int = 10):
    """
    Consultar procesos de SECOP I y II y devolverlos juntos.
    """
    try:
        return await secop_client.fetch_todos(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error unificando procesos: {str(e)}")

# ========================
# 📌 CORS
# ========================
origins = settings.FRONTEND_ORIGINS if isinstance(settings.FRONTEND_ORIGINS, list) else [settings.FRONTEND_ORIGINS]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins + ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========================
# 📌 ROOT
# ========================
@app.get("/")
def root():
    return {"message": "Backend funcionando 🚀"}

# ========================
# 📌 RUTAS ADICIONALES
# ========================
app.include_router(procesos.router)
app.include_router(usuarios.router)
app.include_router(favoritos.router)
app.include_router(sync.router)

from app.services import secop_scraper

@app.get("/procesos/reales")
async def procesos_reales(limit: int = 10):
    """
    Procesos scrapeados en tiempo real desde SECOP II
    """
    try:
        return await secop_scraper.scrape_secop2(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scrapeando SECOP II: {str(e)}")

@app.get("/procesos/reales/{numero}")
async def proceso_real_detalle(numero: str):
    """
    Detalle de un proceso por número (scraping directo)
    """
    try:
        detalle = await secop_scraper.scrape_proceso_detalle(numero)
        if not detalle:
            raise HTTPException(status_code=404, detail="Proceso no encontrado")
        return detalle
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scrapeando detalle: {str(e)}")
