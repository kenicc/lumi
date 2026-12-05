// Protokół urządzenia (firmware/src/net/Net.cpp) przeciw prawdziwym trasom API na atrapie bazy
import { beforeEach, describe, expect, it, vi } from "vitest";
import { memoryDb as fakeDb } from "@/lib/memoryDb";

vi.mock("server-only", () => ({}));
const db = fakeDb();
vi.mock("@/lib/supabase/admin", () => ({ admin: () => db.client }));

const { POST: hello } = await import("@/app/api/device/hello/route");
const { GET: config } = await import("@/app/api/device/config/route");
const { POST: status } = await import("@/app/api/device/status/route");
const { GET: firmware } = await import("@/app/api/device/firmware/route");
const { GET: photo } = await import("@/app/api/device/photo/route");
const { GET: messages } = await import("@/app/api/device/messages/route");
const { POST: event } = await import("@/app/api/device/event/route");

const ID = "ZEANO-C3D4E5";
const SECRET = "a".repeat(64);
const PAIR = "K7MPQ2XR";

const headers = (secret = SECRET, version = 0) => ({
  Authorization: `Bearer ${secret}`,
  "X-Zeano-Device": ID,
  "X-Zeano-Version": String(version),
  "Content-Type": "application/json",
});
const post = (url: string, body: unknown, h = headers()) =>
  new Request(`http://x${url}`, { method: "POST", headers: h, body: JSON.stringify(body) });
const get = (url: string, h = headers()) => new Request(`http://x${url}`, { headers: h });

beforeEach(() => {
  for (const t of Object.keys(db.tables)) db.tables[t] = [];
});

describe("API urządzenia", () => {
  it("rejestracja, parowanie, konfiguracja i stan", async () => {
    let r: Response = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR, variant: "allegro", fw: "Nov 24 2026" }));
    expect(r.status).toBe(200);
    expect(await r.json()).toEqual({ claimed: false });
    expect(db.tables.devices[0].pair_hash).toBeTruthy();

    // przed dodaniem w aplikacji urządzenie słyszy "nieprzypisane" i pokazuje kod parowania
    r = await config(get("/api/device/config"));
    expect(r.status).toBe(409);

    // zły sekret
    r = await config(get("/api/device/config", headers("b".repeat(64))));
    expect(r.status).toBe(401);
    r = await hello(post("/api/device/hello", { id: ID, secret: "b".repeat(64), pair: PAIR }));
    expect(r.status).toBe(403);

    // parowanie (to robi akcja claim): opiekun + pierwsza konfiguracja
    db.tables.members.push({ device_id: ID, user_id: "u1", role: "guardian" });
    Object.assign(db.tables.devices[0], { config: { version: 1, changedBy: "Ania" }, config_version: 1 });

    r = await config(get("/api/device/config"));
    expect(r.status).toBe(200);
    expect((await r.json()).version).toBe(1);
    r = await config(get("/api/device/config", headers(SECRET, 1)));
    expect(r.status).toBe(304);
    expect(r.headers.get("X-Zeano-Inbox")).toBe("0");
    // nowa wiadomość: 304 dalej, ale nagłówek mówi urządzeniu, że warto zapytać o wiadomości
    db.tables.messages.push({ id: 7, device_id: ID, author: "Ania", text: "Hej", created_at: new Date().toISOString(), read_at: null });
    db.tables.messages.push({ id: 9, device_id: "ZEANO-FFFFFF", author: "X", text: "cudza", created_at: new Date().toISOString(), read_at: null });
    r = await config(get("/api/device/config", headers(SECRET, 1)));
    expect(r.status).toBe(304);
    expect(r.headers.get("X-Zeano-Inbox")).toBe("7");

    r = await status(post("/api/device/status", { version: 1, battery: 76, signal: 3, registered: true, lte: false, modem: "SIM800 (2G)", operator: "Orange", sim: true, charging: false, batteryMv: 3950, wifiRssi: -60, uptime: 120, variant: "allegro", fw: "Nov 24 2026" }));
    expect(r.status).toBe(200);
    expect(db.tables.devices[0].applied_version).toBe(1);
    expect((db.tables.devices[0].status as { battery: number }).battery).toBe(76);

    r = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
    expect(await r.json()).toEqual({ claimed: true });
  });

  it("po usunięciu z aplikacji i ponownym parowaniu wersje idą dalej, a nie od 1", async () => {
    // Zeano ma na dysku ustawienia w wersji 15, a jego wiersz został usunięty z aplikacji
    let r: Response = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }, headers(SECRET, 15)));
    expect(await r.json()).toEqual({ claimed: false });
    expect(db.tables.devices[0].applied_version).toBe(15);
    r = await config(get("/api/device/config", headers(SECRET, 15)));
    expect(r.status).toBe(409);  // urządzenie po kilku takich odpowiedziach wraca do parowania
  });

  it("serwer z niższą wersją niż Zeano (np. baza z kopii) podbija numer, zamiast odpowiadać 304", async () => {
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
    db.tables.members.push({ device_id: ID, user_id: "u1", role: "guardian" });
    const { sample } = await import("./fixtures");
    Object.assign(db.tables.devices[0], { settings: sample(), config: { version: 3 }, config_version: 3 });
    let r = await config(get("/api/device/config", headers(SECRET, 9)));
    expect(r.status).toBe(200);
    expect((await r.json()).version).toBe(10);
    expect(db.tables.devices[0].config_version).toBe(10);
    r = await config(get("/api/device/config", headers(SECRET, 10)));
    expect(r.status).toBe(304);
  });

  it("aktualizacje: najnowsza aktywna wersja dla wariantu, nowsza niż zainstalowana", async () => {
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR, variant: "allegro", fw: "0.4.0", build: 4 }));
    let r = await firmware(get("/api/device/firmware"));
    expect(r.status).toBe(204);
    const rel = (build: number, variant = "allegro", active = true) => ({
      variant, build, version: `0.${build}.0`, url: `https://x/${build}.bin`, size: 1234567, sha256: "a".repeat(64), signature: "c2ln", active,
    });
    db.tables.firmware_releases.push(rel(3), rel(5), rel(7, "allegro", false), rel(9, "series"), rel(6));
    r = await firmware(get("/api/device/firmware"));
    expect(r.status).toBe(200);
    const o = await r.json();
    expect(o).toMatchObject({ build: 6, version: "0.6.0", sig: "c2ln", size: 1234567 });
    // po instalacji urządzenie zgłasza build 6 - więcej nie ma
    await status(post("/api/device/status", { version: 0, build: 6 }));
    r = await firmware(get("/api/device/firmware"));
    expect(r.status).toBe(204);
  });

  it("zdjęcia: tylko z własnych kontaktów urządzenia", async () => {
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR, variant: "allegro" }));
    const h = "0123456789abcdef";
    Object.assign(db.tables.devices[0], { settings: { contacts: [{ id: "a", name: "Ania", number: "600100200", color: "#3D8BFD", autoAnswer: false, photo: h }] } });
    await db.client.storage.from("photos").upload(`${ID}/${h}.565`, Buffer.alloc(18432, 7));
    await db.client.storage.from("photos").upload(`ZEANO-FFFFFF/fedcba9876543210.565`, Buffer.alloc(18432, 1));
    let r = await photo(get(`/api/device/photo?h=${h}`));
    expect(r.status).toBe(200);
    expect((await r.arrayBuffer()).byteLength).toBe(18432);
    r = await photo(get(`/api/device/photo?h=fedcba9876543210`)); // cudze zdjęcie
    expect(r.status).toBe(404);
    r = await photo(get(`/api/device/photo?h=${h}`, headers("b".repeat(64))));
    expect(r.status).toBe(401);
  });

  it("wiadomości: nieprzeczytane dla urządzenia, potwierdzenie przeczytania", async () => {
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
    db.tables.messages.push(
      { id: 1, device_id: ID, author: "Ania", text: "Przyjadę o 15", created_at: new Date().toISOString(), read_at: null },
      { id: 2, device_id: "ZEANO-FFFFFF", author: "X", text: "cudza", created_at: new Date().toISOString(), read_at: null },
    );
    let r: Response = await messages(get("/api/device/messages"));
    const list = await r.json();
    expect(list).toHaveLength(1);
    expect(list[0]).toMatchObject({ id: 1, author: "Ania", text: "Przyjadę o 15" });
    r = await event(post("/api/device/event", { type: "message", id: 1, status: "read", at: Math.floor(Date.now() / 1000) }));
    expect(r.status).toBe(200);
    expect(db.tables.messages[0].read_at).toBeTruthy();
    // cudzej wiadomości nie da się oznaczyć
    await event(post("/api/device/event", { type: "message", id: 2, status: "read" }));
    expect(db.tables.messages[1].read_at).toBeNull();
    r = await messages(get("/api/device/messages"));
    expect(await r.json()).toHaveLength(0);
  });

  it("ponowione zdarzenie przypomnienia (zgubiona odpowiedź) nie zapisuje się drugi raz", async () => {
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
    const at = Math.floor(Date.now() / 1000) - 60;
    const e = { type: "reminder", id: "r1", text: "Leki", minute: 480, status: "missed", at };
    expect((await event(post("/api/device/event", e))).status).toBe(200);
    const r = await event(post("/api/device/event", e));
    expect(await r.json()).toMatchObject({ duplicate: true });
    expect(db.tables.reminder_events).toHaveLength(1);
    // to samo przypomnienie później (np. następnego dnia) to nowe zdarzenie
    await event(post("/api/device/event", { ...e, at: at + 30 }));
    expect(db.tables.reminder_events).toHaveLength(2);
  });

  it("ustawienia z menu Zeano: migawka przed parowaniem, zdarzenie po parowaniu", async () => {
    const local = { contacts: [{ id: "d1", name: "Córka", number: "605333444" }], textSize: 1 };
    await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR, local }));
    expect(db.tables.devices[0].local_settings).toMatchObject(local);
    // po sparowaniu: senior dodaje osobę na Zeano, rodzina widzi to w aplikacji
    const { sample } = await import("./fixtures");
    db.tables.members.push({ device_id: ID, user_id: "u1", role: "guardian" });
    Object.assign(db.tables.devices[0], { name: "Mama", settings: sample(), config: { version: 5 }, config_version: 5 });
    const e = { type: "setting", op: "addContact", id: "d9", name: "Wnuczka", number: "605999888" };
    let r = await event(post("/api/device/event", e));
    expect(await r.json()).toMatchObject({ ok: true, saved: true });
    const dev = db.tables.devices[0] as { config_version: number; settings: { contacts: { name: string }[] }; config: { changedBy: string } };
    expect(dev.config_version).toBe(6);
    expect(dev.settings.contacts.at(-1)?.name).toBe("Wnuczka");
    expect(dev.config.changedBy).toBe("");  // Zeano nie pokaże seniorowi jego własnej zmiany
    expect(db.tables.changes.at(-1)).toMatchObject({ author: "Mama (na urządzeniu)", version: 6 });
    // ponowione (zgubiona odpowiedź): bez drugiej wersji
    r = await event(post("/api/device/event", e));
    expect(await r.json()).toMatchObject({ saved: false });
    expect(dev.config_version).toBe(6);
    // zła operacja
    r = await event(post("/api/device/event", { type: "setting", op: "textSize", value: 9 }));
    expect(r.status).toBe(400);
  });

  it("odrzuca zły format danych", async () => {
    const r = await hello(post("/api/device/hello", { id: "ZEANO-zz", secret: "x", pair: "1" }));
    expect(r.status).toBe(400);
  });
});

describe("tożsamość urządzenia zarejestrowana z góry", async () => {
  const { sha256 } = await import("@/lib/deviceAuth");
  const { releaseDevice } = await import("@/lib/cleanup");

  it("tryb ścisły: nieznane id odrzucone, zarejestrowane przyjęte", async () => {
    vi.stubEnv("ZEANO_REQUIRE_PROVISIONED", "1");
    try {
      let r = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
      expect(r.status).toBe(403);
      expect(db.tables.devices).toHaveLength(0);  // nikt nie zajął id
      db.tables.devices.push({ id: ID, secret_hash: sha256(SECRET), pair_hash: null, config_version: 0, applied_version: 0 });
      r = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }));
      expect(await r.json()).toEqual({ claimed: false });
      expect(db.tables.devices[0].pair_hash).toBe(sha256(PAIR));
      r = await hello(post("/api/device/hello", { id: ID, secret: "b".repeat(64), pair: PAIR }));
      expect(r.status).toBe(403);  // podszywanie się pod zarejestrowane id
    } finally {
      vi.unstubAllEnvs();
    }
  });

  it("usunięcie z aplikacji czyści dane, ale Zeano wraca do parowania", async () => {
    db.tables.devices.push({ id: ID, secret_hash: sha256(SECRET), pair_hash: null, name: "Mama", settings: { x: 1 }, config_version: 7, applied_version: 7, status: { battery: 50 } });
    db.tables.members.push({ device_id: ID, user_id: "ania", role: "guardian" });
    db.tables.messages.push({ id: 1, device_id: ID, author: "Ania", text: "Hej" });
    await releaseDevice(ID);
    expect(db.tables.members).toHaveLength(0);
    expect(db.tables.messages).toHaveLength(0);
    expect(db.tables.devices[0]).toMatchObject({ id: ID, secret_hash: sha256(SECRET), name: null, settings: null, status: null, config_version: 0 });
    vi.stubEnv("ZEANO_REQUIRE_PROVISIONED", "1");
    try {
      const r = await hello(post("/api/device/hello", { id: ID, secret: SECRET, pair: PAIR }, headers(SECRET, 7)));
      expect(await r.json()).toEqual({ claimed: false });
      expect(db.tables.devices[0].applied_version).toBe(7);  // nowe ustawienia pójdą od wersji 8
    } finally {
      vi.unstubAllEnvs();
    }
  });
});

describe("wieczorny alarm ładowania przez API stanu", async () => {
  const { sha256 } = await import("@/lib/deviceAuth");
  const { defaultSettings } = await import("@/lib/schema");
  it("zapamiętuje dzień, żeby nie powtarzać", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(Date.UTC(2026, 10, 24, 21, 10));  // 22:10 w Polsce
    try {
      db.tables.devices.push({ id: ID, secret_hash: sha256(SECRET), settings: defaultSettings(), config_version: 1, applied_version: 1, status: null });
      const r = await status(post("/api/device/status", { version: 1, battery: 24, charging: false }));
      expect(r.status).toBe(200);
      expect((db.tables.devices[0].status as { chargeAlertDay?: string }).chargeAlertDay).toBe("2026-11-24");
      await status(post("/api/device/status", { version: 1, battery: 23, charging: false }));
      expect((db.tables.devices[0].status as { chargeAlertDay?: string }).chargeAlertDay).toBe("2026-11-24");
    } finally {
      vi.useRealTimers();
    }
  });
});
