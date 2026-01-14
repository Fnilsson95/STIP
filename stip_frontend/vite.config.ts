import { reactRouter } from "@react-router/dev/vite";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig, loadEnv } from "vite";
import tsconfigPaths from "vite-tsconfig-paths";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");

  const USER_SERVICE_URL = env.VITE_USER_SERVICE_URL || "http://127.0.0.1:8001";
  const ML_SERVICE_URL = env.VITE_ML_SERVICE_URL || "http://127.0.0.1:8002";

  return {
    plugins: [tailwindcss(), reactRouter(), tsconfigPaths()],
    server: {
      proxy: {
        "/user": {
          target: USER_SERVICE_URL,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/user/, ""),
        },

        "/ml": {
          target: ML_SERVICE_URL,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/ml/, ""),
        },
      },
    },
  };
});
