import type { DeviceRow } from "./types";

export const ONLINE_MS = 2 * 60 * 1000;

export function isOnline(d: Pick<DeviceRow, "last_seen">) {
  return !!d.last_seen && Date.now() - new Date(d.last_seen).getTime() < ONLINE_MS;
}

export function batteryText(d: DeviceRow) {
  const b = d.status?.battery;
  if (b === undefined) return "-";
  return `${Math.round(b)}%${d.status?.charging ? " ⚡" : ""}`;
}

export function signalText(d: DeviceRow) {
  const s = d.status;
  if (!s) return "-";
  if (s.sim === false) return "brak SIM";
  if (!s.registered) return "brak";
  return `${"▮".repeat(s.signal ?? 0)}${"▯".repeat(4 - (s.signal ?? 0))}`;
}

// Gdy Zeano jest poza siecią: najbardziej prawdopodobna przyczyna z ostatniego raportu i co zrobić.
// Rodzina widzi "poza siecią" i nie wie, czy dzwonić, jechać, czy czekać.
export function offlineHint(d: Pick<DeviceRow, "status" | "last_seen">): { why: string; todo: string[] } {
  const s = d.status ?? {};
  const callFirst = "Zadzwoń na Zeano - rozmowy działają też bez Wi-Fi, jeśli jest zasięg.";
  if (!d.last_seen) {
    return { why: "Zeano jeszcze ani razu nie połączyło się z serwerem.", todo: ["Sprawdź, czy ma ustawione Wi-Fi: przytrzymaj Dom, potem Wi-Fi."] };
  }
  if (s.battery !== undefined && s.battery <= 15 && !s.charging) {
    return {
      why: `Najpewniej rozładowana bateria (ostatnio ${Math.round(s.battery)}%).`,
      todo: ["Poproś o podłączenie ładowarki. Zeano samo połączy się po włączeniu."],
    };
  }
  if (s.wifiRssi !== undefined && s.wifiRssi < -80) {
    return {
      why: "Ostatnio Wi-Fi było bardzo słabe - Zeano mogło stracić połączenie.",
      todo: ["Poproś, żeby Zeano leżało bliżej routera.", callFirst],
    };
  }
  return {
    why: "Zeano może być wyłączone albo poza zasięgiem Wi-Fi.",
    todo: [callFirst, "Jeśli zmieniło się hasło albo router, ustaw je na Zeano: przytrzymaj Dom, potem Wi-Fi."],
  };
}
