import React, { createContext, useContext, useState, ReactNode, useEffect } from "react";

interface AuthContextType {
  user: string | null;
  login: (username: string) => void;
  logout: () => void;
  loading: boolean; // ✅ agregado
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<string | null>(null);
  const [loading, setLoading] = useState(true); // ✅ agregado

  useEffect(() => {
    // Simulación de chequeo inicial (ejemplo: leer de localStorage o API)
    const savedUser = localStorage.getItem("user");
    if (savedUser) {
      setUser(savedUser);
    }
    setLoading(false); // ✅ cuando termina el chequeo inicial
  }, []);

  const login = (username: string) => {
    setUser(username);
    localStorage.setItem("user", username); // ✅ persistencia opcional
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem("user");
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth debe usarse dentro de un AuthProvider");
  }
  return context;
};
