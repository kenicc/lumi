import { beforeEach, describe, expect, it, vi } from "vitest";

// requireUser bez zalogowanego użytkownika: wraca na tę samą stronę i rozróżnia wygasłą sesję
let cookieList: { name: string; value: string }[] = [];
vi.mock("server-only", () => ({}));
vi.mock("next/headers", () => ({
  headers: async () => new Headers({ "x-zeano-path": "/d/ZEANO-C3D4E5/kontakty" }),
  cookies: async () => ({ getAll: () => cookieList }),
}));
vi.mock("next/navigation", () => ({
  redirect: (to: string) => {
    throw new Error(`redirect:${to}`);
  },
}));
vi.mock("@/lib/supabase/server", () => ({ supabaseServer: async () => ({ auth: { getUser: async () => ({ data: { user: null } }) } }) }));
vi.mock("@/lib/supabase/admin", () => ({ admin: () => ({}) }));

const { requireUser } = await import("@/lib/access");

describe("requireUser bez sesji", () => {
  beforeEach(() => {
    cookieList = [];
  });
  it("pierwsze wejście: logowanie z powrotem na bieżącą stronę", async () => {
    await expect(requireUser()).rejects.toThrow("redirect:/login?next=%2Fd%2FZEANO-C3D4E5%2Fkontakty");
  });
  it("wygasła sesja: dodatkowo expired=1", async () => {
    cookieList = [{ name: "sb-abc-auth-token", value: "x" }];
    await expect(requireUser()).rejects.toThrow(/&expired=1$/);
  });
  it("jawny adres powrotu ma pierwszeństwo", async () => {
    await expect(requireUser("/profil")).rejects.toThrow("redirect:/login?next=%2Fprofil");
  });
});
