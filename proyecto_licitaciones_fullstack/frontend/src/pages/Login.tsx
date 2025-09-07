import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [username, setUsername] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (username.trim() !== "") {
      login(username);
      navigate("/licitaciones");
    }
  };

  return (
    <div className="container">
      <h2>Iniciar Sesión</h2>
      <form onSubmit={handleSubmit} className="card" style={{ maxWidth: "400px" }}>
        <input
          className="input"
          type="text"
          placeholder="Usuario"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        <button className="btn" type="submit" style={{ marginTop: "12px" }}>
          Entrar
        </button>
      </form>
      <p style={{ marginTop: "12px" }}>
        ¿No tienes cuenta? <Link className="link" to="/register">Regístrate</Link>
      </p>
    </div>
  );
}
