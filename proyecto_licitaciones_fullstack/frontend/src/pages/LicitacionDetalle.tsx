// frontend/src/pages/LicitacionDetalle.tsx
import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

export default function LicitacionDetalle() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    fetch(`http://127.0.0.1:8000/procesos/reales/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error("Error cargando proceso");
        return res.json();
      })
      .then((json) => setData(json))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <p className="p-4">Cargando detalle...</p>;
  if (error) return <p className="p-4 text-red-600">Error: {error}</p>;
  if (!data) return <p className="p-4">No se encontró el proceso.</p>;

  return (
    <div className="p-6 bg-white rounded-xl shadow-md">
      <h2 className="text-2xl font-bold mb-4">Detalle del Proceso</h2>
      <div className="space-y-2">
        <p><strong>Número:</strong> {data.numero}</p>
        <p><strong>Título:</strong> {data.titulo}</p>
        <p><strong>Objeto:</strong> {data.objeto}</p>
        <p><strong>Entidad:</strong> {data.entidad}</p>
        <p><strong>Modalidad:</strong> {data.modalidad}</p>
        <p><strong>Estado:</strong> {data.estado}</p>
        <p><strong>Monto (COP):</strong> {data.monto_cop}</p>
        <p><strong>Fecha publicación:</strong> {data.fecha_publicacion}</p>
      </div>
    </div>
  );
}
