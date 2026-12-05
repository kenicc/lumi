// Zrzuty ekranów aplikacji do docs/ekrany/ (README). Na trybie demo, bez Supabase:
//   npm run build && npm run ekrany
import { spawn } from "node:child_process";
import { chromium } from "playwright";

const PORT = 3211;
const BASE = `http://localhost:${PORT}`;
const D = "/d/ZEANO-C3D4E5";
const SCREENS = [
  ["01_lista", "/"],
  ["02_urzadzenie", D],
  ["03_kontakty", `${D}/kontakty`],
  ["04_ekran", `${D}/ekran`],
  ["06_wyglad", `${D}/wyglad`],
  ["07_dostepnosc", `${D}/dostepnosc`],
  ["13_przypomnienia", `${D}/przypomnienia`],
];

const server = spawn("npx", ["next", "start", "-p", String(PORT)], {
  env: {
    ...process.env,
    ZEANO_DEMO: "1",
    NEXT_PUBLIC_SUPABASE_URL: "https://demo.invalid",
    NEXT_PUBLIC_SUPABASE_ANON_KEY: "demo",
    SUPABASE_SERVICE_ROLE_KEY: "demo",
  },
  stdio: "ignore",
  detached: true,
});

try {
  for (let i = 0; ; i++) {
    try {
      if ((await fetch(`${BASE}/login`)).ok) break;
    } catch {}
    if (i > 120) throw new Error("serwer nie wstał");
    await new Promise((r) => setTimeout(r, 500));
  }
  const browser = await chromium.launch({ args: ["--lang=pl-PL"], env: { ...process.env, LANG: "pl_PL.UTF-8", LANGUAGE: "pl" } });  // format godziny w polu "O której" (24h)
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, locale: "pl-PL" });
  for (const [name, path] of SCREENS) {
    await page.goto(BASE + path, { waitUntil: "networkidle" });
    await page.screenshot({ path: `docs/ekrany/${name}.png` });
    console.log("zapisano", name);
  }
  await browser.close();
} finally {
  process.kill(-server.pid);
}
