import { defineConfig } from "vitest/config";
import path from "node:path";

export default defineConfig({
  resolve: { alias: { "@": path.resolve(__dirname, "src") } },
  // tsconfig ma "jsx": "preserve" (wymaga tego Next.js); testy importują też komponenty .tsx,
  // więc tu JSX zamieniamy na wywołania React (Vite 8 / oxc)
  oxc: { jsx: { runtime: "automatic" } },
  test: { include: ["test/**/*.test.ts"] },
});
