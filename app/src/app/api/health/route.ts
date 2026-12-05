// Stan wdrożenia: 200 gdy aplikacja może działać, 503 z listą braków. Do sprawdzenia po wdrożeniu
// i do monitoringu (np. UptimeRobot). Szczegóły w src/lib/health.ts.
import { NextResponse } from "next/server";
import { health } from "@/lib/health";

export const dynamic = "force-dynamic";

export async function GET() {
  const h = await health();
  return NextResponse.json(h, { status: h.ok ? 200 : 503, headers: { "Cache-Control": "no-store" } });
}
