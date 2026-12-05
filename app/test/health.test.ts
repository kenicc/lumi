import { describe, expect, it, vi } from "vitest";
import { memoryDb } from "@/lib/memoryDb";

vi.mock("server-only", () => ({}));
let client: unknown = memoryDb().client;
vi.mock("@/lib/supabase/admin", () => ({ admin: () => client }));
const { health } = await import("@/lib/health");

const FULL = {
  NEXT_PUBLIC_SUPABASE_URL: "u", NEXT_PUBLIC_SUPABASE_ANON_KEY: "a", SUPABASE_SERVICE_ROLE_KEY: "s",
  NEXT_PUBLIC_VAPID_PUBLIC_KEY: "p", VAPID_PRIVATE_KEY: "v", VAPID_SUBJECT: "mailto:x", CRON_SECRET: "c",
};

describe("health", () => {
  it("komplet: ok, powiadomienia i harmonogram", async () => {
    expect(await health(FULL)).toEqual({ ok: true, missing: [], db: "ok", push: true, cron: true, provisioned: false });
  });
  it("brak klucza serwisowego: nie ok, nazwa zmiennej na liście, baza niesprawdzana", async () => {
    const h = await health({ ...FULL, SUPABASE_SERVICE_ROLE_KEY: "" });
    expect(h.ok).toBe(false);
    expect(h.missing).toEqual(["SUPABASE_SERVICE_ROLE_KEY"]);
  });
  it("baza nie odpowiada: brak połączenia, bez treści błędu", async () => {
    client = { from: () => ({ select: () => ({ limit: async () => ({ data: null, error: { message: "secret detail" } }) }) }) };
    const h = await health(FULL);
    expect(h).toMatchObject({ ok: false, db: "brak połączenia" });
    expect(JSON.stringify(h)).not.toContain("secret detail");
  });
  it("stary schemat: brakująca kolumna", async () => {
    client = { from: () => ({ select: (c: string) => ({ limit: async () => ({ data: [], error: c === "local_settings" ? { message: "column" } : null }) }) }) };
    expect((await health(FULL)).db).toBe("nieaktualny schemat");
  });
});
