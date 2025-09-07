# backend/app/services/secop_client.py
import os
import httpx
from typing import List, Dict

# ===========================
# 📌 URLs de Socrata y API oficial
# ===========================
SECOP1_URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"   # SECOP I (Socrata)
SECOP2_SOC = "https://www.datos.gov.co/resource/p6dx-8zbt.json"   # SECOP II (Socrata espejo)
SECOP2_API = "https://api.colombiacompra.gov.co/releases"         # SECOP II (API oficial)

# 🔹 Flag para usar Socrata o API oficial
MODO_SECOP2 = os.getenv("SECOP2_MODE", "socrata")  # valores: "socrata" | "oficial"

# ===========================
# 📌 Normalizadores
# ===========================
def normalize_secop1(item: dict) -> dict:
    return {
        "numero": item.get("numero_de_proceso") or "",
        "titulo": item.get("titulo_del_proceso") or "Sin título",
        "entidad": item.get("entidad") or "",
        "modalidad": item.get("modalidad_de_contratacion") or "",
        "ubicacion": item.get("departamento") or "",
        "estado": item.get("estado_del_proceso") or "",
        "objeto": item.get("objeto_a_contratar") or "",
        "monto_cop": float(item.get("cuantia", 0)) if item.get("cuantia") else None,
        "fecha_publicacion": item.get("fecha_de_publicacion"),
    }

def normalize_secop2(item: dict) -> dict:
    return {
        "numero": item.get("proceso") or "",
        "titulo": item.get("descripcion_proceso") or "Sin título",
        "entidad": item.get("entidad") or "",
        "modalidad": item.get("modalidad") or "",
        "ubicacion": item.get("departamento") or "",
        "estado": item.get("estado_proceso") or "",
        "objeto": item.get("objeto") or "",
        "monto_cop": float(item.get("valor_proceso", 0)) if item.get("valor_proceso") else None,
        "fecha_publicacion": item.get("fecha_publicacion"),
    }

# ===========================
# 📌 Fetchers
# ===========================
async def fetch_secop1(limit: int = 10) -> List[Dict]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(SECOP1_URL, params={"$limit": limit})
        r.raise_for_status()
        data = r.json()
        return [normalize_secop1(p) for p in data]

async def fetch_secop2(limit: int = 10) -> List[Dict]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        if MODO_SECOP2 == "socrata":
            r = await client.get(SECOP2_SOC, params={"$limit": limit})
        else:
            headers = {"Authorization": f"Bearer {os.getenv('SECOP2_API_KEY', '')}"}
            r = await client.get(SECOP2_API, params={"limit": limit}, headers=headers)
        r.raise_for_status()
        data = r.json()
        return [normalize_secop2(p) for p in data]

async def fetch_todos(limit: int = 10) -> Dict:
    s1 = await fetch_secop1(limit)
    s2 = await fetch_secop2(limit)
    return {"secop1": s1, "secop2": s2}
