// Kiedy powiadomić rodzinę (czysta logika, testowana). Dokumentacja v2.0: "Aplikacja rodziny ostrzega przy 20%".
// Alarmujemy tylko przy przejściu progu, nie przy każdym raporcie - powiadomienia nie mogą męczyć.
import type { DeviceStatus } from "./types";

export interface Alert {
  title: string;
  body: string;
}

export const OFFLINE_AFTER_MS = 2 * 60 * 60 * 1000;

const BATTERY_LEVELS = [20, 10];  // od najwyższego
const NONE = 101;                 // żaden próg nie zgłoszony
const REARM = 5;                  // o tyle musi wzrosnąć, żeby ten sam próg zgłosić znowu

/**
 * Najniższy zgłoszony próg baterii i ewentualny nowy alarm. Procent liczony z napięcia skacze
 * (zwłaszcza gdy modem nadaje): 21-20-21-20 nie może dawać powiadomienia za każdym razem.
 * Próg uzbraja się ponownie po ładowaniu albo po wzroście o REARM punktów.
 */
export function batteryAlert(prev: DeviceStatus | null, next: DeviceStatus): { level: number; alert: number | null } {
  let level = prev?.alertLevel;
  if (level === undefined) {
    // raporty sprzed tej zmiany: zgłoszony był próg, poniżej którego już był poprzedni odczyt
    const was = prev?.battery;
    level = was === undefined ? NONE : ([...BATTERY_LEVELS].reverse().find((l) => was <= l) ?? NONE);
  }
  const now = next.battery;
  if (now === undefined) return { level, alert: null };
  if (next.charging) return { level: NONE, alert: null };
  while (level !== NONE && now >= level + REARM) {
    const i = BATTERY_LEVELS.indexOf(level);
    level = i > 0 ? BATTERY_LEVELS[i - 1] : NONE;
  }
  const crossed = [...BATTERY_LEVELS].reverse().find((l) => now <= l && l < level!);
  return crossed === undefined ? { level, alert: null } : { level: crossed, alert: crossed };
}

// Dzień i minuta w Polsce - urządzenia i rodziny są w jednej strefie (jak przypomnienia)
export function warsaw(now: number): { day: string; minute: number } {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Warsaw", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
      .formatToParts(new Date(now))
      .map((x) => [x.type, x.value]),
  );
  return { day: `${p.year}-${p.month}-${p.day}`, minute: Number(p.hour) * 60 + Number(p.minute) };
}

export const CHARGE_ALERT_BELOW = 30;  // poniżej tego noc bez ładowania grozi rozładowaniem jutro

/**
 * Zeano poprosiło wieczorem o ładowarkę (chargeAt), a 2 godziny później nadal się nie ładuje i ma
 * mało baterii: rodzina dostaje jedno powiadomienie do północy - może zadzwonić i przypomnieć.
 * Wyłączone razem z przypomnieniem na urządzeniu (chargeAt = null).
 */
export function chargeAlert(prev: DeviceStatus | null, next: DeviceStatus, chargeAt: string | null, now = Date.now()) {
  const day = prev?.chargeAlertDay;
  if (!chargeAt || next.charging || next.battery === undefined || next.battery >= CHARGE_ALERT_BELOW) return { day, alert: false };
  const [h, m] = chargeAt.split(":").map(Number);
  const t = warsaw(now);
  const from = Math.min(h * 60 + m + 120, 23 * 60);
  if (t.minute < from || day === t.day) return { day, alert: false };
  return { day: t.day, alert: true };
}

export function statusAlerts(prev: DeviceStatus | null, next: DeviceStatus, name: string, now = Date.now(), chargeAt: string | null = null): Alert[] {
  const out: Alert[] = [];
  if (chargeAlert(prev, next, chargeAt, now).alert)
    out.push({
      title: `${name}: Zeano nie ładuje się na noc (${Math.round(next.battery!)}%)`,
      body: "Zeano wieczorem poprosiło o ładowarkę, ale nadal nie jest podłączone. Jutro może się rozładować - zadzwoń i przypomnij.",
    });
  if (batteryAlert(prev, next).alert !== null)
    out.push({ title: `${name}: słaba bateria (${Math.round(next.battery!)}%)`, body: "Przypomnij o podłączeniu ładowarki - rozładowane Zeano nie odbierze rozmowy." });
  if (prev?.sim !== false && next.sim === false)
    out.push({ title: `${name}: brak karty SIM`, body: "Zeano nie może dzwonić ani odbierać rozmów. Sprawdź kartę SIM." });
  if (signalAlert(prev, next, now).alert)
    out.push({ title: `${name}: brak zasięgu`, body: "Zeano nie łączy się z siecią komórkową od 10 minut. Rozmowy nie dochodzą." });
  return out;
}

export const NO_SIGNAL_ALERT_MS = 10 * 60 * 1000;

/**
 * Brak zasięgu zgłaszamy dopiero po 10 minutach i raz na przerwę: chwilowa utrata sieci (zmiana
 * stacji, winda) nie może budzić rodziny. Stan trzyma serwer w statusie (lostAt, signalAlerted).
 */
export function signalAlert(prev: DeviceStatus | null, next: DeviceStatus, now = Date.now()) {
  if (next.registered !== false || next.sim === false) return { lostAt: undefined, alerted: false, alert: false };
  const lostAt = prev?.registered === false && prev.lostAt ? prev.lostAt : new Date(now).toISOString();
  const already = prev?.registered === false && !!prev.signalAlerted;
  const alert = !already && now - Date.parse(lostAt) >= NO_SIGNAL_ALERT_MS;
  return { lostAt, alerted: already || alert, alert };
}

export function offlineAlert(name: string): Alert {
  return { title: `${name}: brak połączenia od 2 godzin`, body: "Sprawdź, czy Zeano jest włączone i naładowane. Rozmowy mogą nie dochodzić." };
}

export function backOnlineAlert(name: string): Alert {
  return { title: `${name}: znów w sieci`, body: "Zeano połączyło się ponownie." };
}

export function silentReminderAlert(name: string, items: { text: string; time: string }[]): Alert {
  const list = items.map((r) => `„${r.text}” (${r.time})`).join(", ");
  return {
    title: `${name}: nie wiadomo, czy było przypomnienie`,
    body: `${list} - Zeano nie łączy się od wcześniej, więc mogło nie przypomnieć. Warto zadzwonić.`,
  };
}
