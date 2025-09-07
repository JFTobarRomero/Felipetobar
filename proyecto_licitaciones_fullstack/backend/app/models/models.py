from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

# ------------------------------
# Procesos (SECOP)
# ------------------------------
class Proceso(Base):
    __tablename__ = "procesos"
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String, unique=True, index=True)
    titulo = Column(String, index=True)
    entidad = Column(String, index=True)
    modalidad = Column(String, index=True, nullable=True)
    ubicacion = Column(String, index=True, nullable=True)
    estado = Column(String, index=True, nullable=True)
    objeto = Column(String, nullable=True)
    monto_cop = Column(Float, default=0.0)
    monto_usd = Column(Float, default=0.0)
    fecha_publicacion = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    favoritos = relationship("Favorito", back_populates="proceso")


# ------------------------------
# Usuarios
# ------------------------------
class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, nullable=True)
    company_name = Column(String, nullable=True)
    password_hash = Column(String)  # 🔑 Guardamos contraseña en hash

    favoritos = relationship("Favorito", back_populates="usuario")


# ------------------------------
# Favoritos
# ------------------------------
class Favorito(Base):
    __tablename__ = "favoritos"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    proceso_id = Column(Integer, ForeignKey("procesos.id"))

    usuario = relationship("Usuario", back_populates="favoritos")
    proceso = relationship("Proceso", back_populates="favoritos")
