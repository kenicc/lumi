import { describe, expect, it } from "vitest";
import { offlineHint } from "@/lib/status";

const seen = new Date(Date.now() - 3 * 3600_000).toISOString();

describe("offlineHint", () => {
  it("nigdy nie połączone: najpierw Wi-Fi", () => {
    expect(offlineHint({ status: null, last_seen: null }).why).toMatch(/ani razu/);
  });
  it("niska bateria bez ładowania: ładowarka", () => {
    const h = offlineHint({ status: { battery: 9, charging: false }, last_seen: seen });
    expect(h.why).toMatch(/bateria \(ostatnio 9%\)/);
    expect(h.todo[0]).toMatch(/ładowarki/);
  });
  it("ładuje się: to nie bateria", () => {
    expect(offlineHint({ status: { battery: 9, charging: true }, last_seen: seen }).why).not.toMatch(/bateria/);
  });
  it("słabe Wi-Fi: bliżej routera", () => {
    expect(offlineHint({ status: { battery: 80, wifiRssi: -88 }, last_seen: seen }).todo[0]).toMatch(/routera/);
  });
  it("brak wskazówek: zadzwoń i sprawdź Wi-Fi", () => {
    const h = offlineHint({ status: { battery: 80, wifiRssi: -55 }, last_seen: seen });
    expect(h.todo.join(" ")).toMatch(/Zadzwoń.*Wi-Fi/);
  });
});
