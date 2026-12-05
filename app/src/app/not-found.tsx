// Zły albo stary link (np. do urządzenia usuniętego z aplikacji) - po polsku i z drogą powrotu
export default function NotFound() {
  return (
    <main>
      <h1>Nie ma takiej strony</h1>
      <p>Link mógł być stary albo urządzenie zostało usunięte z aplikacji.</p>
      <a className="btn primary" href="/">Twoje urządzenia</a>
    </main>
  );
}
