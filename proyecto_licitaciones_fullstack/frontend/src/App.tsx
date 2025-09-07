import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Home from "./pages/Home";
import LicitacionesSecop from "./pages/LicitacionesSecop";
import LicitacionDetalle from "./pages/LicitacionDetalle";
import Login from "./pages/Login";
import Register from "./pages/Register";
import { AuthProvider } from "./context/AuthContext";
import PrivateRoute from "./components/PrivateRoute";
import ErrorBoundary from "./components/ErrorBoundary";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
          <ErrorBoundary>
            {/* Navbar global */}
            <Navbar />
          </ErrorBoundary>

          {/* Contenido principal */}
          <div style={{ flex: 1 }}>
            <Routes>
              {/* Públicas */}
              <Route
                path="/"
                element={
                  <ErrorBoundary>
                    <Home />
                  </ErrorBoundary>
                }
              />
              <Route
                path="/login"
                element={
                  <ErrorBoundary>
                    <Login />
                  </ErrorBoundary>
                }
              />
              <Route
                path="/register"
                element={
                  <ErrorBoundary>
                    <Register />
                  </ErrorBoundary>
                }
              />

              {/* Protegidas */}
              <Route
                path="/licitaciones"
                element={
                  <PrivateRoute>
                    <ErrorBoundary>
                      <LicitacionesSecop />
                    </ErrorBoundary>
                  </PrivateRoute>
                }
              />
              <Route
                path="/licitaciones/:id"
                element={
                  <PrivateRoute>
                    <ErrorBoundary>
                      <LicitacionDetalle />
                    </ErrorBoundary>
                  </PrivateRoute>
                }
              />
            </Routes>
          </div>

          <ErrorBoundary>
            {/* Footer global */}
            <Footer />
          </ErrorBoundary>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}