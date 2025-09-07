import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { registerUser } from "../services/api"; // ✅ ya está tipado

export default function Register() {
  const [email, setEmail] = useState("");
  const [nombre, setNombre] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await registerUser({ email, nombre });
      login(res.email); // ✅ ahora TS reconoce que es string
      navigate("/licitaciones");
    } catch (err: any) {
      alert("Error en el registro: " + err.message);
    }
  };

  return (
    <div className="container">
      <h2>Crear Cuenta</h2>
      <form onSubmit={handleSubmit} className="card" style={{ maxWidth: "400px" }}>
        <input
          className="input"
          type="text"
          placeholder="Nombre completo"
          value={nombre}
          onChange={(e) => setNombre(e.target.value)}
        />
        <input
          className="input"
          type="email"
          placeholder="Correo electrónico"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          style={{ marginTop: "12px" }}
        />
        <button className="btn" type="submit" style={{ marginTop: "12px" }}>
          Registrarse
        </button>
      </form>
      <p style={{ marginTop: "12px" }}>
        ¿Ya tienes cuenta? <Link className="link" to="/login">Inicia sesión</Link>
      </p>
    </div>
  );
}
