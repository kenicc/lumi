import { describe, expect, it, vi } from "vitest";
import { memoryDb } from "@/lib/memoryDb";
import { sample } from "./fixtures";

vi.mock("server-only", () => ({}));
const db = memoryDb();
let broken = false;  // baza niedostępna: update zwraca błąd
const brokenClient = {
  from: () => ({ update: () => ({ eq: () => ({ eq: () => ({ select: async () => ({ data: null, error: { message: "fetch failed" } }) }) }) }) }),
};
vi.mock("@/lib/supabase/admin", () => ({ admin: () => (broken ? brokenClient : db.client) }));
vi.mock("next/cache", () => ({ revalidatePath: () => {} }));
vi.mock("next/navigation", () => ({
  redirect: (url: string) => {
    throw new Error(`REDIRECT ${url}`);
  },
}));
// Ania otworzyła stronę, gdy Zeano miało wersję 4 - zanim zapisał Marek
const stale = { id: "L1", settings: sample(), config_version: 4 };
vi.mock("@/lib/access", () => ({
  requireMember: async () => ({ user: { id: "ania" }, role: "guardian", device: stale }),
  getProfile: async () => ({ display_name: "Ania", form: "f" }),
}));

describe("zapis ustawień przez dwie osoby naraz", async () => {
  const { saveSettings } = await import("@/lib/store");
  it("zmiana Ani nakłada się na zapis Marka, zamiast go nadpisać", async () => {
    const marek = sample();
    marek.sound.ringVolume = 3;  // Marek zdążył zapisać wersję 5
    db.tables.devices.push({ id: "L1", settings: marek, config_version: 5 });

    await expect(
      saveSettings("L1", "weather", (s) => { s.weather = { place: "Gdańsk", lat: 54.35, lon: 18.65 }; }, "/d/L1/pogoda"),
    ).rejects.toThrow("REDIRECT /d/L1/pogoda?ok=1");

    const row = db.tables.devices.find((d) => d.id === "L1") as { settings: ReturnType<typeof sample>; config_version: number };
    expect(row.config_version).toBe(6);
    expect(row.settings.weather.place).toBe("Gdańsk");
    expect(row.settings.sound.ringVolume).toBe(3);
    expect(db.tables.changes.at(-1)).toMatchObject({ author: "Ania", version: 6 });
  });
});

describe("zapis przy niedostępnej bazie", async () => {
  const { saveSettings } = await import("@/lib/store");
  it("mówi, że się nie udało, a nie że ktoś zmienił ustawienia", async () => {
    broken = true;
    try {
      await expect(
        saveSettings("L1", "weather", (s) => { s.weather = { place: "Sopot", lat: 54.44, lon: 18.56 }; }, "/d/L1/pogoda"),
      ).rejects.toThrow(/REDIRECT \/d\/L1\/pogoda\?err=Nie%20uda%C5%82o%20si%C4%99%20zapisa%C4%87/);
    } finally {
      broken = false;
    }
  });
});
