// Dostępność (axe): kontrast, podpisy pól, nazwy przycisków na wszystkich stronach urządzenia.
// Z aplikacji korzystają też starsze osoby z rodziny - błąd tu to realny problem, nie kosmetyka.
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const D = "/d/ZEANO-C3D4E5";
const PAGES = [
  "/login",
  "/",
  "/profil",
  "/prywatnosc",
  D,
  ...["kontakty", "ekran", "radio", "wyglad", "pogoda", "dostepnosc", "przypomnienia", "wiadomosci", "wifi", "osoby", "zaproponuj"].map((p) => `${D}/${p}`),
];

for (const scheme of ["light", "dark"] as const) for (const path of PAGES) {
  test(`dostępność (${scheme}): ${path}`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto(path);
    const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
    const found = r.violations.map((v) => `${v.id} (${v.impact}): ${v.nodes.map((n) => n.target.join(" ")).slice(0, 3).join(", ")}`);
    expect(found, found.join("\n")).toEqual([]);
  });
}
