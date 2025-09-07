// src/services/api.ts

// ================== 🔹 Tipos compartidos con backend ==================
export type ProcesoSECOP = {
  numero: string;
  titulo: string;
  entidad: string;
  modalidad: string;
  ubicacion: string;
  estado: string;
  objeto: string;
  monto_cop?: number;
  monto_usd?: number;
  fecha_publicacion?: string;
  [k: string]: any;
};

export type Proceso = ProcesoSECOP & {
  id: number; // Solo los procesos guardados en DB local tienen id
};

export type Usuario = {
  id: number;
  email: string;
  nombre: string;
};

export type Favorito = {
  id: number;
  usuario: Usuario;
  proceso: Proceso;
};

export type Paginado<T = Proceso> = {
  total: number;
  page: number;
  page_size: number;
  items: T[];
};

// ================== 🔹 Configuración base ==================
export const API_BASE: string =
  import.meta.env.VITE_API_BASE || "http://127.0.0.1:8001";

// ✅ Helper para manejo de errores
async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    const info = body || res.statusText || "Error en la petición";
    throw new Error(`[${res.status}] ${res.url} -> ${info}`);
  }
  return res.json() as Promise<T>;
}

// ================== 🔹 Procesos ==================

// Obtener procesos directamente de SECOP (sin pasar por DB local)
export async function getProcesosExternos(
  { origen = "secop1", limit = 10 }: { origen?: "secop1" | "secop2"; limit?: number } = {},
  signal?: AbortSignal
): Promise<ProcesoSECOP[]> {
  const res = await fetch(
    `${API_BASE}/procesos/externos?origen=${origen}&limit=${limit}`,
    { signal }
  );
  return handleResponse<ProcesoSECOP[]>(res);
}

// Obtener lista de procesos guardados en DB local
export async function getProcesos(
  { q = "", estado = "", entidad = "", page = 1, page_size = 10 }:
  { q?: string; estado?: string; entidad?: string; page?: number; page_size?: number } = {},
  signal?: AbortSignal
): Promise<Paginado> {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (estado) params.set("estado", estado);
  if (entidad) params.set("entidad", entidad);
  params.set("page", String(page));
  params.set("page_size", String(page_size));

  const res = await fetch(`${API_BASE}/procesos/?${params.toString()}`, { signal });
  return handleResponse<Paginado>(res);
}

// Obtener detalle de un proceso (desde DB local)
export async function getProceso(id: number, signal?: AbortSignal): Promise<Proceso> {
  const res = await fetch(`${API_BASE}/procesos/${id}`, { signal });
  return handleResponse<Proceso>(res);
}

// Sincronizar (traer procesos recientes desde SECOP a la DB local)
export async function seed(signal?: AbortSignal): Promise<{ creados: number }> {
  const res = await fetch(`${API_BASE}/sync/seed`, { method: "POST", signal });
  return handleResponse<{ creados: number }>(res);
}

// ================== 🔹 Usuarios ==================

// Registrar un nuevo usuario
export async function registerUser(data: { email: string; nombre: string }): Promise<Usuario> {
  const res = await fetch(`${API_BASE}/usuarios/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  return handleResponse<Usuario>(res);
}

// Obtener usuario por ID
export async function getUsuario(id: number, signal?: AbortSignal): Promise<Usuario> {
  const res = await fetch(`${API_BASE}/usuarios/${id}`, { signal });
  return handleResponse<Usuario>(res);
}

// ================== 🔹 Favoritos ==================

// Guardar un favorito
export async function addFavorito(data: { usuario_id: number; proceso_id: number }): Promise<Favorito> {
  const res = await fetch(`${API_BASE}/favoritos/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  return handleResponse<Favorito>(res);
}

// Listar favoritos de un usuario
export async function getFavoritos(usuario_id: number, signal?: AbortSignal): Promise<Favorito[]> {
  const res = await fetch(`${API_BASE}/favoritos/?usuario_id=${usuario_id}`, { signal });
  return handleResponse<Favorito[]>(res);
}
// 🔹 Obtener procesos unificados (SECOP I y II)
export async function getProcesosTodos(
  limit: number = 10,
  signal?: AbortSignal
): Promise<{ secop1: ProcesoSECOP[]; secop2: ProcesoSECOP[] }> {
  const res = await fetch(`${API_BASE}/procesos/todos?limit=${limit}`, { signal });
  return handleResponse<{ secop1: ProcesoSECOP[]; secop2: ProcesoSECOP[] }>(res);
}
