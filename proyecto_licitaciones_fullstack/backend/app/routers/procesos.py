import json
import asyncio
from fastapi import APIRouter, Depends, Query, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import Optional
from app.db.database import SessionLocal
from app.models.models import Proceso
from app.schemas.schemas import ProcesoCreate, ProcesoOut, Paginado
from app.services.secop import obtener_procesos

router = APIRouter(prefix="/procesos", tags=["Procesos"])

# Dependencia de DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 🔹 Opción 1: Traer procesos desde SECOP (no DB)
@router.get("/externos")
def listar_procesos_externos(
    limit: int = Query(10, ge=1, le=100),
    origen: str = Query("secop1", description="secop1 o secop2")
):
    """
    Endpoint que consulta directamente en SECOP.
    - origen=secop1 → trae de SECOP I (sin token)
    - origen=secop2 → trae de SECOP II (con token)
    """
    return obtener_procesos(limit=limit, origen=origen)

# 🔹 Opción 2: Procesos almacenados en la BD local
@router.get("/", response_model=Paginado)
def listar_procesos(
    q: Optional[str] = Query(default=None, description="Búsqueda por texto"),
    estado: Optional[str] = None,
    entidad: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
):
    query = db.query(Proceso)
    if q:
        like = f"%{q.lower()}%"
        query = query.filter(
            (Proceso.titulo.ilike(like)) | 
            (Proceso.objeto.ilike(like)) | 
            (Proceso.numero.ilike(like))
        )
    if estado:
        query = query.filter(Proceso.estado == estado)
    if entidad:
        query = query.filter(Proceso.entidad == entidad)

    total = query.count()
    items = query.order_by(Proceso.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Paginado(total=total, page=page, page_size=page_size, items=items)

# 🔹 Obtener detalle desde BD
@router.get("/{proceso_id}", response_model=ProcesoOut)
def obtener_proceso(proceso_id: int, db: Session = Depends(get_db)):
    p = db.query(Proceso).filter(Proceso.id == proceso_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Proceso no encontrado")
    return p

# 🔹 Crear en BD
@router.post("/", response_model=ProcesoOut)
def crear_proceso(payload: ProcesoCreate, db: Session = Depends(get_db)):
    p = Proceso(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


# 🔹 Compat: permitir que `/procesos?origen=secop1&limit=10` funcione como externos
@router.get("")
def proxy_externos_si_origen(
    limit: Optional[int] = Query(None, ge=1, le=100),
    origen: Optional[str] = Query(None, description="secop1 o secop2"),
    q: Optional[str] = None,
    estado: Optional[str] = None,
    entidad: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
):
    if origen is not None:
        return obtener_procesos(limit=limit or 10, origen=origen)
    # Caso normal: listado desde BD paginado
    query = db.query(Proceso)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Proceso.titulo.ilike(like)) |
            (Proceso.objeto.ilike(like)) |
            (Proceso.numero.ilike(like))
        )
    if estado:
        query = query.filter(Proceso.estado == estado)
    if entidad:
        query = query.filter(Proceso.entidad == entidad)
    total = query.count()
    items = query.order_by(Proceso.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Paginado(total=total, page=page, page_size=page_size, items=items)


# 🔹 WebSocket para "tiempo real": envía la lista cada `interval` segundos

# 🔹 WebSocket avanzado con filtros dinámicos por mensaje
@router.websocket("/ws")
async def ws_procesos(websocket: WebSocket, origen: str = "secop1", interval: int = 30, limit: int = 10):
    await websocket.accept()
    # Estado por conexión
    state = {"origen": origen, "interval": int(interval), "limit": int(limit), "entidad": None, "estado": None}
    async def fetch_and_send():
        try:
            data = obtener_procesos(limit=state["limit"], origen=state["origen"])
            # Filtro sencillo en backend (opcional): entidad/estado si vienen
            if isinstance(data, list):
                if state["entidad"]:
                    data = [d for d in data if str(d.get("entidad","")).lower().find(str(state["entidad"]).lower()) >= 0]
                if state["estado"]:
                    data = [d for d in data if str(d.get("estado","")).lower().find(str(state["estado"]).lower()) >= 0]
            await websocket.send_json(data)
        except Exception as e:
            try:
                await websocket.send_json({"error": f"{type(e).__name__}: {str(e)}"})
            except Exception:
                pass

    async def listener():
        # Recibe mensajes JSON con filtros y actualiza el estado
        while True:
            msg = await websocket.receive_text()
            try:
                payload = json.loads(msg)
                if isinstance(payload, dict):
                    for k in ["origen", "entidad", "estado"]:
                        if k in payload and payload[k] is not None:
                            state[k] = payload[k]
                    if "limit" in payload and payload["limit"] is not None:
                        try:
                            state["limit"] = int(payload["limit"])
                        except Exception:
                            pass
                    if "interval" in payload and payload["interval"] is not None:
                        try:
                            state["interval"] = max(5, int(payload["interval"]))
                        except Exception:
                            pass
                # Enviar respuesta inmediata cuando cambian filtros
                await fetch_and_send()
            except Exception:
                # Ignora mensajes inválidos
                pass

    async def ticker():
        while True:
            await fetch_and_send()
            await asyncio.sleep(state["interval"])

    try:
        await asyncio.gather(listener(), ticker())
    except WebSocketDisconnect:
        return
    except Exception:
        try:
            await websocket.close()
        except Exception:
            pass
