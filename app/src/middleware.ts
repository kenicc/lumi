import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";

// Odświeża sesję logowania przy każdym wejściu na stronę (API urządzenia jest pominięte)
export async function middleware(req: NextRequest) {
  // adres bieżącej strony dla requireUser: po zalogowaniu wracamy dokładnie tam (np. /d/X/kontakty)
  req.headers.set("x-zeano-path", req.nextUrl.pathname + req.nextUrl.search);
  if (process.env.ZEANO_DEMO === "1") return NextResponse.next({ request: req });
  let res = NextResponse.next({ request: req });
  const sb = createServerClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, {
    cookies: {
      getAll: () => req.cookies.getAll(),
      setAll: (list) => {
        list.forEach(({ name, value }) => req.cookies.set(name, value));
        res = NextResponse.next({ request: req });
        list.forEach(({ name, value, options }) => res.cookies.set(name, value, options));
      },
    },
  });
  await sb.auth.getUser();
  return res;
}

export const config = {
  matcher: ["/((?!api/device|api/health|prywatnosc|_next/static|_next/image|icons|manifest.webmanifest|sw.js|favicon.ico).*)"],
};
