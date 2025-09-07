import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const Navbar = () => {
  const { user, logout } = useAuth();

  return (
    <nav className="nav">
      <div className="nav-inner container">
        {/* Logo / Marca */}
        <div className="brand">
          <span className="brand-badge">📦</span>
          <span>Plataforma de Licitaciones</span>
        </div>

        {/* Menú */}
        <div className="menu row">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
            Inicio
          </NavLink>

          {/* Solo accesibles si está logueado */}
          {user && (
            <NavLink
              to="/licitaciones"
              className={({ isActive }) => (isActive ? "active" : "")}
            >
              Licitaciones
            </NavLink>
          )}

          {/* Botones de login/logout */}
          {!user ? (
            <>
              <NavLink to="/login" className={({ isActive }) => (isActive ? "active" : "")}>
                Login
              </NavLink>
              <NavLink to="/register" className={({ isActive }) => (isActive ? "active" : "")}>
                Registro
              </NavLink>
            </>
          ) : (
            <button onClick={logout} className="btn">
              Salir
            </button>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;


