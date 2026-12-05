"use client";

// Zamiast pustego ekranu: zrozumiały komunikat i powrót
export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <main>
      <h1>Coś poszło nie tak</h1>
      <p>Zeano działa dalej na ostatnich ustawieniach. Spróbuj ponownie za chwilę.</p>
      {/* w produkcji Next.js zastępuje treść błędu angielskim opisem - dla pomocy liczy się kod */}
      {error.digest && <p className="dim small">Kod błędu dla pomocy: {error.digest}</p>}
      <div className="row">
        <button className="btn primary" onClick={reset}>Spróbuj ponownie</button>
        <a className="btn" href="/">Strona główna</a>
      </div>
    </main>
  );
}
