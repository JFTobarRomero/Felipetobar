from typing import List, Dict
from datetime import date
import requests
import os

# =========================
# URLs oficiales
# =========================
SECOP_I_URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
SECOP_II_TOKEN_URL = "https://www.colombiacompra.gov.co/oauth/token"
SECOP_II_PROCESOS_URL = "https://www.colombiacompra.gov.co/api/procesos"

# =========================
# Credenciales de SECOP II
# (se deben cargar de variables de entorno)
# =========================
SECOP_CLIENT_ID = os.getenv("SECOP_CLIENT_ID")
SECOP_CLIENT_SECRET = os.getenv("SECOP_CLIENT_SECRET")

# =========================
# MAPEOS DE DATOS
# =========================

def mapear_procesos_secop1(data: List[Dict]) -> List[Dict]:
    """
    Normaliza los campos de SECOP I para que sean consistentes con SECOP II y simulados.
    """
    procesos = []
    for item in data:
        procesos.append({
            "numero": item.get("numero_de_proceso", ""),
            "titulo": item.get("objeto_a_contratar", ""),
            "entidad": item.get("entidad", ""),
            "modalidad": item.get("modalidad_de_contratacion", ""),
            "ubicacion": item.get("departamento_y_municipio", ""),
            "estado": item.get("estado_del_proceso", ""),
            "objeto": item.get("objeto_a_contratar", ""),
            "monto_cop": item.get("valor_del_proceso", "0"),
            "fecha_publicacion": item.get("fecha_de_publicacion", "")
        })
    return procesos


def mapear_procesos_secop2(data: List[Dict]) -> List[Dict]:
    """
    Normaliza los campos de SECOP II para que coincidan con los de SECOP I y simulados.
    """
    procesos = []
    for item in data:
        procesos.append({
            "numero": item.get("numeroProceso", ""),
            "titulo": item.get("tituloProceso", ""),
            "entidad": item.get("entidad", ""),
            "modalidad": item.get("modalidad", ""),
            "ubicacion": item.get("departamento", ""),
            "estado": item.get("estadoProceso", ""),
            "objeto": item.get("objetoContrato", ""),
            "monto_cop": item.get("valorEstimado", "0"),
            "fecha_publicacion": item.get("fechaPublicacion", "")
        })
    return procesos


# =========================
# FUNCIONES DE CONSUMO
# =========================

def obtener_procesos_secop1(limit: int = 10) -> List[Dict]:
    """
    Trae procesos reales desde SECOP I.
    """
    try:
        response = requests.get(SECOP_I_URL, params={"$limit": limit})
        if response.status_code == 200:
            data = response.json()
            return mapear_procesos_secop1(data)
        return [{"error": f"No se pudieron obtener procesos de SECOP I. Status: {response.status_code}"}]
    except Exception as e:
        return [{"error": f"Excepción al conectar con SECOP I: {str(e)}"}]


def obtener_token_secop2() -> str:
    """
    Solicita un token de acceso para SECOP II vía OAuth.
    """
    if not SECOP_CLIENT_ID or not SECOP_CLIENT_SECRET:
        return None

    try:
        response = requests.post(SECOP_II_TOKEN_URL, json={
            "client_id": SECOP_CLIENT_ID,
            "client_secret": SECOP_CLIENT_SECRET,
            "grant_type": "client_credentials"
        })
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")
        return None
    except Exception as e:
        print(f"Error al obtener token SECOP II: {e}")
        return None


def obtener_procesos_secop2(limit: int = 10) -> List[Dict]:
    """
    Trae procesos reales desde SECOP II (requiere credenciales OAuth).
    """
    token = obtener_token_secop2()
    if not token:
        return [{"error": "No se pudo obtener el token de SECOP II (¿ya configuraste client_id y client_secret?)"}]

    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(SECOP_II_PROCESOS_URL, headers=headers, params={"limit": limit})
        if response.status_code == 200:
            data = response.json()
            return mapear_procesos_secop2(data)
        return [{"error": f"No se pudieron obtener procesos de SECOP II. Status: {response.status_code}"}]
    except Exception as e:
        return [{"error": f"Excepción al conectar con SECOP II: {str(e)}"}]


def obtener_procesos(limit: int = 10, origen: str = "secop1") -> List[Dict]:
    """
    Método general.
    """
    if origen == "secop2":
        return obtener_procesos_secop2(limit)
    elif origen == "simulado":
        return obtener_procesos_simulados()
    return obtener_procesos_secop1(limit)


# =========================
# Procesos simulados
# =========================
def obtener_procesos_simulados() -> List[Dict]:
    return [
        {
            "numero": "LP-2025-0001",
            "titulo": "Construcción de vías terciarias",
            "entidad": "Invías",
            "modalidad": "Licitación Pública",
            "ubicacion": "Cundinamarca",
            "estado": "Abierto",
            "objeto": "Construcción y mantenimiento de vías terciarias en la región",
            "monto_cop": 2500000000,
            "monto_usd": 650000,
            "fecha_publicacion": date.today().isoformat(),
        },
        {
            "numero": "CD-2025-0412",
            "titulo": "Software gestión educativa",
            "entidad": "Ministerio de Educación",
            "modalidad": "Contratación Directa",
            "ubicacion": "Bogotá D.C.",
            "estado": "En evaluación",
            "objeto": "Adquisición de software para gestión académica y administrativa",
            "monto_cop": 780000000,
            "monto_usd": 202000,
            "fecha_publicacion": date.today().isoformat(),
        }
    ]


# =========================
# EJECUCIÓN DIRECTA (para pruebas locales)
# =========================
if __name__ == "__main__":
    print("=== Procesos desde SECOP I (reales) ===")
    for p in obtener_procesos(limit=5, origen="secop1"):
        print(p)

    print("\n=== Procesos simulados (modo pruebas) ===")
    for p in obtener_procesos(limit=2, origen="simulado"):
        print(p)

    print("\n=== Procesos desde SECOP II (reales, si tienes credenciales) ===")
    for p in obtener_procesos(limit=5, origen="secop2"):
        print(p)

""""""