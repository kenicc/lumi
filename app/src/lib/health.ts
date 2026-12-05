import "server-only";
import { admin } from "./supabase/admin";

// Stan wdrożenia dla /api/health: czy da się działać i czego brakuje. Bez wartości zmiennych,
// bez liczby urządzeń i bez treści błędów - strona jest publiczna.
export type Health = {
  ok: boolean;
  missing: string[];  // wymagane zmienne, których brak
  db: "ok" | "brak połączenia" | "nieaktualny schemat";
  push: boolean;      // powiadomienia skonfigurowane
  cron: boolean;      // harmonogram (alert o braku połączenia) skonfigurowany
  provisioned: boolean; // tryb rejestracji z góry (ZEANO_REQUIRE_PROVISIONED)
};

const REQUIRED = ["NEXT_PUBLIC_SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_ANON_KEY", "SUPABASE_SERVICE_ROLE_KEY"];
const PUSH = ["NEXT_PUBLIC_VAPID_PUBLIC_KEY", "VAPID_PRIVATE_KEY", "VAPID_SUBJECT"];

export async function health(env: Record<string, string | undefined> = process.env): Promise<Health> {
  const missing = REQUIRED.filter((k) => !env[k]);
  let db: Health["db"] = "brak połączenia";
  if (!missing.length) {
    try {
      const base = await admin().from("devices").select("id").limit(1);
      if (!base.error) {
        // kolumna z ostatniej zmiany schema.sql: brak = schemat nie był uruchomiony ponownie
        const latest = await admin().from("devices").select("local_settings").limit(1);
        db = latest.error ? "nieaktualny schemat" : "ok";
      }
    } catch {
      db = "brak połączenia";
    }
  }
  return {
    ok: !missing.length && db === "ok",
    missing,
    db,
    push: PUSH.every((k) => !!env[k]),
    cron: !!env.CRON_SECRET,
    provisioned: env.ZEANO_REQUIRE_PROVISIONED === "1",
  };
}
