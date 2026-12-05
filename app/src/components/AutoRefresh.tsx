"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

// Odświeża stan urządzenia (bateria, ostatni kontakt) bez przeładowania strony: co kilkanaście sekund,
// gdy strona jest widoczna, i od razu po powrocie do aplikacji z tła (inaczej stan sprzed godziny
// wisiałby jeszcze do 20 s).
export function AutoRefresh({ seconds = 20 }: { seconds?: number }) {
  const router = useRouter();
  useEffect(() => {
    const t = setInterval(() => {
      if (document.visibilityState === "visible") router.refresh();
    }, seconds * 1000);
    const back = () => {
      if (document.visibilityState === "visible") router.refresh();
    };
    document.addEventListener("visibilitychange", back);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", back);
    };
  }, [router, seconds]);
  return null;
}
