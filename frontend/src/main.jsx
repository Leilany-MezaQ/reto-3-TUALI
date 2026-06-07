import React from "react";
import { createRoot } from "react-dom/client";
import { VoiceProvider } from "./context/VoiceContext";
import { AppProvider } from "./context/AppContext";
import App from "./App";
import "./styles/tuali.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <VoiceProvider>
      <AppProvider>
        <App />
      </AppProvider>
    </VoiceProvider>
  </React.StrictMode>
);
