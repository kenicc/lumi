import { describe, expect, it } from "vitest";
import { pairedText, summarize } from "@/lib/summary";
import { sample } from "./fixtures";

describe("summarize", () => {
  it("dodanie kontaktu w trzech formach", () => {
    const a = sample();
    const b = sample();
    b.contacts.push({ id: "marek", name: "Marek", number: "602300400", color: "#2E7D32", autoAnswer: false });
    expect(summarize(a, b, "f")).toBe("dodała kontakt Marek");
    expect(summarize(a, b, "m")).toBe("dodał kontakt Marek");
    expect(summarize(a, b, "n")).toBe("dodaje kontakt Marek");
  });
  it("usunięcie stacji", () => {
    const a = sample();
    const b = sample();
    b.media = b.media.filter((m) => m.name !== "Jedynka");
    expect(summarize(a, b, "f")).toBe("usunęła stację Jedynka");
  });
  it("kilka zmian naraz", () => {
    const a = sample();
    const b = sample();
    b.display.textSize = 2;
    b.sound.ringVolume = 10;
    expect(summarize(a, b, "m")).toBe("zmienił wygląd ekranu i inne ustawienia");
  });
  it("zmiana kolejności kontaktów", () => {
    const a = sample();
    const b = sample();
    b.contacts.reverse();
    expect(summarize(a, b, "n")).toBe("zmienia kontakty");
  });
  it("nowe zdjęcie kontaktu", () => {
    const a = sample();
    const b = sample();
    b.contacts[1].photo = "fedcba9876543210";
    expect(summarize(a, b, "f")).toBe("dodała zdjęcie: Basia");
  });
  it("parowanie", () => {
    expect(pairedText("f")).toBe("połączyła Zeano z aplikacją");
  });
});

describe("przypomnienie o ładowaniu", () => {
  it("opis zmiany dla urządzenia", async () => {
    const { summarize } = await import("@/lib/summary");
    const { defaultSettings } = await import("@/lib/schema");
    const a = defaultSettings();
    const b = structuredClone(a);
    b.battery.chargeAt = "21:00";
    expect(summarize(a, b, "f")).toBe("ustawiła przypomnienie o ładowaniu na 21:00");
    b.battery.chargeAt = null;
    expect(summarize(a, b, "m")).toBe("wyłączył przypomnienie o ładowaniu");
  });
  it("stare ustawienia bez pola dostają 20:00", async () => {
    const { SettingsSchema, defaultSettings } = await import("@/lib/schema");
    const { battery: _, ...old } = defaultSettings();
    expect(SettingsSchema.parse(old).battery.chargeAt).toBe("20:00");
  });
});
