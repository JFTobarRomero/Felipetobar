from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date

# ------------------------------
# Procesos (SECOP)
# ------------------------------
class ProcesoBase(BaseModel):
    numero: str
    titulo: str
    entidad: str
    modalidad: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: Optional[str] = None
    objeto: Optional[str] = None
    monto_cop: Optional[float] = 0.0
    monto_usd: Optional[float] = 0.0
    fecha_publicacion: Optional[date] = None

class ProcesoCreate(ProcesoBase):
    pass

class ProcesoOut(ProcesoBase):
    id: int
    class Config:
        from_attributes = True

# ------------------------------
# Usuarios
# ------------------------------
class UsuarioBase(BaseModel):
    username: str
    email: EmailStr
    phone: Optional[str] = None
    company_name: Optional[str] = None

class UsuarioCreate(UsuarioBase):
    password: str  # 🔑 Lo agregamos solo aquí

class UsuarioOut(UsuarioBase):
    id: int
    class Config:
        from_attributes = True

# ------------------------------
# Favoritos
# ------------------------------
class FavoritoCreate(BaseModel):
    usuario_id: int
    proceso_id: int

class FavoritoOut(BaseModel):
    id: int
    usuario: UsuarioOut
    proceso: ProcesoOut
    class Config:
        from_attributes = True

# ------------------------------
# Paginado
# ------------------------------
class Paginado(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[ProcesoOut]
