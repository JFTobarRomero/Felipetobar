import React from "react";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        © {new Date().getFullYear()} Plataforma de Licitaciones
      </div>
    </footer>
  );
}
