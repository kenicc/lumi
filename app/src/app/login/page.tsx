import { LoginForm } from "./LoginForm";

export default async function Login({ searchParams }: { searchParams: Promise<{ next?: string; deleted?: string; expired?: string }> }) {
  const { next, deleted, expired } = await searchParams;
  const safeNext = next && next.startsWith("/") && !next.startsWith("//") ? next : "/";
  return (
    <main>
      <h1>Zeano</h1>
      <p className="dim">Aplikacja dla rodziny i opiekunów. Tu ustawiasz kontakty, radio i wygląd Zeano, a urządzenie samo pobiera zmiany.</p>
      {deleted && <div className="flash ok" role="status">Konto zostało usunięte.</div>}
      {expired && (
        <div className="flash err" role="status">
          Sesja wygasła - zaloguj się ponownie. Po zalogowaniu wrócisz na tę samą stronę; niezapisane zmiany trzeba wprowadzić jeszcze raz.
        </div>
      )}
      <LoginForm next={safeNext} />
      <p className="small"><a href="/prywatnosc">Prywatność - jakie dane przechowujemy</a></p>
    </main>
  );
}
