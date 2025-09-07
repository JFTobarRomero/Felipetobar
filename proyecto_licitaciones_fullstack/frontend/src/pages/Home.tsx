import React from "react";
import { useNavigate } from "react-router-dom";
import { seed } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Home() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [loading, setLoading] = React.useState(false);

  const seedClick = async () => {
    setLoading(true);
    try {
      await seed();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {/* Hero principal */}
      <section className="hero">
        <div className="container">
          <h1 style={{ fontSize: "2rem", margin: "0 0 8px" }}>
            Bienvenido 👋
          </h1>
          <p style={{ color: "#345", maxWidth: 680 }}>
            Consulta licitaciones en tiempo real, filtra por estado y entidad y
            revisa el detalle completo de cada proceso.{" "}
            {!user && (
              <b>
                Necesitas una cuenta para acceder al detalle completo de las
                licitaciones.
              </b>
            )}
          </p>

          <div className="row" style={{ marginTop: 12 }}>
            <button
              className="btn"
              onClick={() => navigate("/licitaciones")}
            >
              Ver licitaciones
            </button>
            <button
              className="btn"
              onClick={seedClick}
              disabled={loading}
            >
              {loading ? "Cargando..." : "Cargar datos de ejemplo"}
            </button>
          </div>
        </div>
      </section>

      {/* Resumen */}
      <div className="container">
        <h2 style={{ margin: "16px 0" }}>Resumen</h2>
        <div className="cards">
          <div className="card">
            <b>Procesos activos</b>
            <div className="badge" style={{ marginTop: 8 }}>
              En vivo
            </div>
            <p style={{ marginTop: 8 }}>Consulta y filtra procesos.</p>
          </div>
          <div className="card">
            <b>Favoritos</b>
            <p style={{ marginTop: 8 }}>
              Guarda procesos para seguirlos fácilmente.
            </p>
          </div>
          <div className="card">
            <b>Alertas</b>
            <p style={{ marginTop: 8 }}>
              Recibe notificaciones de tu interés.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

