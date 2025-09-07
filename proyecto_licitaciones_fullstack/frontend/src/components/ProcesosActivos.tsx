import React, { useEffect, useState } from "react";
import { getProcesosExternos } from "../services/api"; 

type ProcesoSECOP = Record<string, any>;

function toWsUrl(httpUrl: string): string {
  if (httpUrl.startsWith("https://")) return httpUrl.replace("https://", "wss://");
  if (httpUrl.startsWith("http://")) return httpUrl.replace("http://", "ws://");
  return "ws://" + httpUrl;
}

export default function ProcesosActivos() {
  const [procesos, setProcesos] = useState<ProcesoSECOP[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [origen, setOrigen] = useState<"secop1" | "secop2">("secop1");
  const [limit] = useState<number>(10);

  // 🔄 función única
  const refrescarAhora = async () => {
    try {
      setLoading(true);
      const data = await getProcesosExternos({ origen, limit });
      setProcesos(data);
    } catch (e: any) {
      setError(e?.message || "Error al refrescar");
    } finally {
      setLoading(false);
    }
  };

  // 🔌 WebSocket
  useEffect(() => {
    let ws: WebSocket | null = null;
    let closed = false;

    const connect = () => {
      const base = (import.meta as any).env?.VITE_API_BASE || "http://127.0.0.1:8000";
      const wsUrl = toWsUrl(base) + `/procesos/ws?origen=${origen}&interval=30&limit=${limit}`;
      try {
        ws = new WebSocket(wsUrl);
        ws.onmessage = (ev) => {
          try {
            const data = JSON.parse(ev.data);
            if (Array.isArray(data)) setProcesos(data);
          } catch {}
        };
        ws.onclose = () => {
          if (!closed) setTimeout(connect, 3000);
        };
      } catch {}
    };
    connect();
    return () => {
      closed = true;
      if (ws) ws.close();
    };
  }, [origen, limit]);

  // 🔁 Carga inicial
  useEffect(() => {
    refrescarAhora();
  }, [origen]);

  // 🔄 Polling de respaldo
  useEffect(() => {
    const id = setInterval(refrescarAhora, 30000);
    return () => clearInterval(id);
  }, [origen]);

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Procesos en tiempo real</h2>

      {/* Selector SECOP */}
      <div className="mb-4">
        <label className="mr-2 font-semibold">Origen:</label>
        <select
          value={origen}
          onChange={(e) => setOrigen(e.target.value as "secop1" | "secop2")}
          className="border rounded p-2"
        >
          <option value="secop1">SECOP I</option>
          <option value="secop2">SECOP II</option>
        </select>
      </div>

      {loading && <p className="text-gray-500">Cargando procesos...</p>}
      {error && <p className="text-red-500">Error: {error}</p>}

      <ul>
        {procesos.map((p, i) => {
          const titulo =
            p.tender?.title || p.objeto || p.objeto_a_contratar || p.titulo || "Sin título";
          const estado =
            p.tender?.status || p.estado || p.estado_del_proceso || "N/D";
          const entidad =
            p.parties?.[0]?.name || p.entidad || p.nombre_entidad || "N/A";

          return (
            <li
              key={p.id || p.NumeroProceso || i}
              className="border p-3 my-2 rounded bg-gray-50"
            >
              <strong className="block">{titulo}</strong>
              <span className="block text-sm text-gray-600">
                Entidad: {entidad}
              </span>
              <span className="block text-sm text-gray-600">
                Estado: {estado}
              </span>

              <button
                onClick={refrescarAhora}
                className="bg-blue-500 text-white px-3 py-1 rounded mt-2"
              >
                Refrescar
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
