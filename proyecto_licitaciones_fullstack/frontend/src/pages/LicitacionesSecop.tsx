// frontend/src/pages/LicitacionesSecop.tsx
import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";

type Proceso = {
  numero?: string;
  titulo?: string;
  entidad?: string;
  modalidad?: string;
  estado?: string;
  objeto?: string;
  monto_cop?: number;
  fecha_publicacion?: string;
};

export default function LicitacionesSecop() {
  const [procesos, setProcesos] = useState<Proceso[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    fetch("http://127.0.0.1:8000/procesos/reales?limit=20", {
      signal: controller.signal,
    })
      .then((res) => {
        if (!res.ok) throw new Error("Error cargando procesos");
        return res.json();
      })
      .then((data) => setProcesos(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));

    return () => controller.abort();
  }, []);

  if (loading) return <p className="p-4">Cargando procesos...</p>;
  if (error) return <p className="p-4 text-red-600">Error: {error}</p>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Procesos de Licitación</h1>
      {procesos.length === 0 ? (
        <p>No hay procesos disponibles.</p>
      ) : (
        <div className="grid gap-4">
          {procesos.map((proc, index) => (
            <div
              key={proc.numero || index}
              className="border rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow"
            >
              <h2 className="text-lg font-semibold">{proc.titulo}</h2>
              <p><strong>Número:</strong> {proc.numero || "N/A"}</p>
              <p><strong>Entidad:</strong> {proc.entidad}</p>
              <p><strong>Modalidad:</strong> {proc.modalidad}</p>
              <p><strong>Estado:</strong> {proc.estado}</p>
              <p><strong>Objeto:</strong> {proc.objeto}</p>
              <p>
                <strong>Monto:</strong>{" "}
                {proc.monto_cop
                  ? proc.monto_cop.toLocaleString("es-CO", {
                      style: "currency",
                      currency: "COP",
                    })
                  : "No disponible"}
              </p>
              <p><strong>Fecha publicación:</strong> {proc.fecha_publicacion}</p>
              <div className="mt-3">
                <Link
                  to={`/licitaciones/${proc.numero || index}`}
                  className="px-3 py-1 bg-blue-500 text-white rounded-lg shadow-sm hover:bg-blue-600 hover:shadow-md hover:-translate-y-0.5 transform transition-all duration-200"
                >
                  Ver detalle
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
