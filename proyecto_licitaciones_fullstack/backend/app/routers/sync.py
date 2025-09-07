from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.models import Proceso
from app.services.secop import obtener_procesos_simulados

router = APIRouter(prefix="/sync", tags=["Sincronización"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/seed", response_model=dict)
def seed_procesos(db: Session = Depends(get_db)):
    datos = obtener_procesos_simulados()
    creados = 0
    for d in datos:
        existe = db.query(Proceso).filter(Proceso.numero == d["numero"]).first()
        if not existe:
            p = Proceso(**d)
            db.add(p)
            creados += 1
    db.commit()
    return {"creados": creados}
