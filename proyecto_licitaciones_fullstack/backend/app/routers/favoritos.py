from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import SessionLocal
from app.models.models import Favorito, Usuario, Proceso
from app.schemas.schemas import FavoritoCreate, FavoritoOut

router = APIRouter(prefix="/favoritos", tags=["Favoritos"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=FavoritoOut)
def agregar_favorito(payload: FavoritoCreate, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id == payload.usuario_id).first()
    proceso = db.query(Proceso).filter(Proceso.id == payload.proceso_id).first()
    if not usuario or not proceso:
        raise HTTPException(status_code=404, detail="Usuario o Proceso no encontrado")
    fav = Favorito(usuario_id=usuario.id, proceso_id=proceso.id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav

@router.get("/", response_model=List[FavoritoOut])
def listar_favoritos(usuario_id: int, db: Session = Depends(get_db)):
    favs = db.query(Favorito).filter(Favorito.usuario_id == usuario_id).all()
    return favs

@router.delete("/{favorito_id}")
def eliminar_favorito(favorito_id: int, db: Session = Depends(get_db)):
    fav = db.query(Favorito).filter(Favorito.id == favorito_id).first()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorito no encontrado")
    db.delete(fav)
    db.commit()
    return {"ok": True}
