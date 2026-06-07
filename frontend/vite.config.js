import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // En dev, /auth /products /cart /orders /agent /loyalty /goal /report -> backend
      "^/(auth|products|categories|bestsellers|promotions|coupons|cart|orders|agent|loyalty|goal|report)": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
