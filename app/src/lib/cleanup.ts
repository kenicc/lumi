import "server-only";
import { RETENTION_DAYS } from "./account";
import { admin } from "./supabase/admin";

// Pliki urządzenia w magazynie (zdjęcia kontaktów, muzyka) - przy usuwaniu Zeano z aplikacji
export async function deleteDeviceFiles(deviceId: string) {
  const st = admin().storage;
  for (const bucket of ["photos", "music"]) {
    const { data } = await st.from(bucket).list(deviceId, { limit: 1000 });
    const paths = (data ?? []).map((f) => `${deviceId}/${f.name}`);
    if (paths.length) await st.from(bucket).remove(paths);
  }
}

// Tabele z danymi o urządzeniu i jego rodzinie (wszystkie mają device_id).
export const DEVICE_DATA_TABLES = ["members", "invites", "changes", "messages", "contact_proposals", "reminder_events"] as const;

// Zwolnienie Zeano (usunięcie z aplikacji, usunięcie konta opiekuna): znikają wszystkie dane osobowe -
// rodzina, kontakty, wiadomości, pliki, ostatni stan - ale zostaje tożsamość urządzenia (id i skrót
// sekretu). Bez niej Zeano zarejestrowane z góry (ZEANO_REQUIRE_PROVISIONED) nie wróciłoby do parowania.
export async function releaseDevice(deviceId: string) {
  const db = admin();
  await deleteDeviceFiles(deviceId);
  for (const t of DEVICE_DATA_TABLES) await db.from(t).delete().eq("device_id", deviceId);
  await db
    .from("devices")
    .update({
      name: null, settings: null, config: null, config_version: 0, applied_version: 0,
      status: null, local_settings: null, pair_hash: null, offline_alerted: false,
    })
    .eq("id", deviceId);
}

// Usuwa stare dane zgodnie z RETENTION_DAYS (wywoływane z harmonogramu)
export async function purgeOldData(now = Date.now()) {
  const db = admin();
  const before = (days: number) => new Date(now - days * 86400_000).toISOString();
  await db.from("reminder_events").delete().lt("at", before(RETENTION_DAYS.reminderEvents));
  await db.from("messages").delete().lt("created_at", before(RETENTION_DAYS.messages));
  await db.from("changes").delete().lt("created_at", before(RETENTION_DAYS.changes));
}
