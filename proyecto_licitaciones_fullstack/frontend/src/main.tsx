import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles/index.css"; // ✅ Importación corregida

// Render de la app
createRoot(document.getElementById("root") as HTMLElement).render(
  <App />
);
