# Obudowa Zeano v3 (styl zeano_p_v2.2, wymiary od części)

![Widok od frontu](front.png)

![Złożenie](podglad.png)

Model `zeano_v3.scad` (OpenSCAD) przenosi projekt **zeano_p_v2.2** (Creality Print, 23.11.2026) i dopasowuje go do części. Pinout wszystkich modułów: [../pinout/pinout.png](../pinout/pinout.png).

## Poprawka z 05.12: front i tył się nie składały

**Przyczyna:** kołnierz tyłu, czyli rant wchodzący 2,4 mm we front, zahaczał o kilka rzeczy:
- nachodził ok. 0,8 mm na 4 słupki wkrętów M3 frontu (w narożnikach);
- trafiał w paski z przyciskami (lut, przewody) przy prawej i dolnej ścianie;
- trafiał we wtyki Dupont od ESP32 i SIM800L, które sięgają za linię łączenia.

**Teraz luzy są celowo duże.** Lepiej lekki luz niż części, które się nie złożą. Ustawienie trzymają 4 wkręty M3, a nie wcisk.

| Co | Luz |
| --- | --- |
| kołnierz tyłu do ścian frontu | 0,7 mm z każdej strony (było 0,4) |
| kołnierz do słupków wkrętów | 1,2 mm |
| kołnierz do pasków przycisków, wtyków i modułów | 1 mm (kołnierz jest w tych miejscach wycięty) |
| górna krawędź kołnierza | faza 0,8 mm, sama się naprowadza |
| dociski paska prawej kolumny | 0,5 mm krótsze; na czubek naklej kawałek taśmy piankowej 1 mm |
| nasadki przycisków w otworach | 0,5 mm (było 0,45) |

Kołnierz został na górnym boku, w dwóch odcinkach na lewym boku i w jednym na prawym, co w zupełności wystarcza do ustawienia części.

**Kontrola w `eksport.py`:** przed eksportem model składa front z tyłem i sprawdza dwie rzeczy:
- część wspólna obu połówek musi być pusta;
- tak samo po przesunięciu tyłu o 0,5 mm w każdą z 4 stron, czyli wszędzie musi być co najmniej 0,5 mm luzu.

Jeśli któryś warunek nie jest spełniony, eksport kończy się błędem. Kontrola sprawdzona na celowo za ciasnym kołnierzu (luz 0,3 mm): zgłasza błąd.

**Wystarczy przedrukować tył** (`tyl_prototyp.stl`) i nasadki (`przyciski.stl`). Wszystko razem jest w `zeano_v3_prototyp.3mf`. **Front się nie zmienił.**

Taśma piankowa na dociskach: 0,5 mm szczeliny dla tolerancji wydruku i płytki. Pianka ją wypełnia, więc pasek nie lata przy wciskaniu przycisków. Bez pianki obudowa też się złoży, tylko przyciski kolumny będą miały lekki luz.

## Wersja z 04.12: ekran za płytą, wszystko z zapasem

**Ekran nie wchodził w otwór.** Otwór był liczony dla ramki leżącej na środku obrazu, a w panelach 2,8" ramka zwykle jest przesunięta (po stronie taśmy szersza o kilka mm). Teraz:
- **szkło leży za płytą frontu**, a okno ma wymiar obrazu + 1,5 mm z każdej strony (z fazą od frontu, żeby krawędź nie zasłaniała obrazu z boku). Położenie ramki na płytce przestaje mieć znaczenie, liczy się tylko położenie obrazu (C = 8, D = 7 mm);
- płytka ekranu ma **0,8 mm luzu** w kątownikach (było 0,3);
- między szkłem a płytą idzie taśma piankowa 0,5 mm.

Jeśli wolisz szkło równo z frontem (ramka w otworze, jak w v2.2): ustaw `ekran_montaz = "w_otworze"` i wpisz `rama_lewo`, `rama_dol` - odległość od lewej i dolnej krawędzi płytki do krawędzi szklanej ramki.

**Najpierw wydrukuj `test_ekranu.stl`** (ok. 20 min): kawałek płyty z oknem i kątownikami. Jeśli moduł ekranu w nim pasuje, front też będzie pasował.

![Próbka ekranu od środka](test_ekranu.png)

**Luzy pod druk FDM** (otwory wychodzą zwykle 0,2-0,3 mm mniejsze):

| Co | Luz z każdej strony |
| --- | --- |
| nasadki przycisków w otworach | 0,5 mm (było 0,3) |
| płytka ekranu w kątownikach | 0,8 mm (było 0,3) |
| kołnierz tyłu we froncie | 0,7 mm (było 0,2) - szczegóły w poprawce z 05.12 |
| otwory USB-C | 13 x 7 mm (wtyczka ma ok. 12 x 6,5) |
| oś enkodera | otwór 7,8 mm na gwint M7 |

**Części z zapasem 1 mm:** model sprawdza kolizje tak, jakby każdy moduł był o 1 mm większy z każdej strony niż w tabeli.

**Najmniejsza obudowa, w której to się mieści: 126 x 79 x 38,5 mm.** Wymiary nie są zgadywane:
- szerokość wynika z części: ściany + listwa ekranu z wtykiem (16,5 mm) + płytka ekranu + kolumna przycisków;
- wysokość i głębokość wyszukuje `python3 minimalizuj.py` - próbuje coraz mniejsze i sprawdza kolizje modelu. Mniejsza się nie da:
  - wysokość 78: prawa kolumna przycisków wchodzi na dolny rząd;
  - głębokość 38: enkoder (płytka 19 mm) wchodzi na paski z przyciskami.

Żeby się zmniejszyła, głośnik stoi obok koszyczka 18650 (nie nad nim), a SIM800L tuż obok paska prawej kolumny.

**Moduły mają oparcie w tyle obudowy:**
- ESP32: dwie prowadnice wzdłuż górnej krawędzi i **ogranicznik** na końcu naprzeciw USB-C - przy wkładaniu wtyczki płytka nie ucieknie w głąb;
- koszyczek 18650: niska listwa (1,8 mm) od strony ESP32, przechodzi pod jego elementami.

**Mikrofon** jest z lewej strony frontu: między prawą kolumną a dolnym rzędem jest tylko kilka mm, a kapsuła ma 9,7 mm. Kontrola kolizji obejmuje teraz też przyciski (nasadka z przyciskiem 12 x 12), a dolny przycisk kolumny i Dzwoń dzieli taki sam odstęp 3 mm jak pozostałe. Po zmianie wymiarów części: `python3 minimalizuj.py --zapisz`, potem `python3 eksport.py`.

## Wersja z 02.12: większa z lewej, wszystkie komponenty w środku

![Rozmieszczenie części](uklad.png)

Rysunek powstaje z tych samych liczb co model (`python3 uklad.py`). OpenSCAD sam sprawdza:
- czy części nie nachodzą na siebie, na słupki wkrętów, dociski ani paski z przyciskami;
- czy nic nie wystaje przez ściany;
- czy otwór nie wypada na łączeniu frontu z tyłem.

Gdy coś jest nie tak, w konsoli pojawia się `UWAGA: ...`.

| Wariant | Wymiary | Co w środku |
| --- | --- | --- |
| **prototyp** | **126 x 79 x 38,5 mm** (z gałką enkodera 141 mm szerokości) | moduły z Allegro: ESP32 na goldpinach, SIM800L, 18650, TP4056, enkoder, DS3231 |
| docelowy | 109 x 80 x 22,5 mm | własna płytka PCB i płaski akumulator (bez zapasu z lewej) |

**Dlaczego szersza z lewej (+18 mm w prototypie):** listwa 9 pinów ekranu jest przy lewej krawędzi płytki. Wtyki Dupont wbite prosto w tył weszłyby w przewody ESP32. Dlatego w prototypie listwa jest kątowa (piny w lewo), a wtyki leżą płasko w pasie przy lewej ścianie. Wystarcza też miejsca na gniazda USB-C w lewej ścianie.

### Gdzie co leży (patrząc od frontu)

| Część | Wymiary przyjęte w modelu | Położenie | Głębokość od frontu |
| --- | --- | --- | --- |
| Ekran 2,8" ST7789 | płytka 81 x 55, moduł 7 mm | szkłem za płytą frontu, okno = obraz + 1,5 mm | 2,5-9,5 mm |
| Listwa ekranu (kątowa + Dupont) | 16 mm w lewo od płytki | pas przy lewej ścianie | 8,3-10,9 mm |
| Paski z przyciskami 12 x 12 | płytka uniwersalna | prawa kolumna i dolny rząd | 10,7-14,8 mm |
| **YD-ESP32-S3** | 69 x 25,5 mm | środek-lewo, USB-C w lewej ścianie | elementy do dna, piny z wtykami w stronę frontu: 13,2-34,5 mm |
| **Ogniwo 18650 w koszyczku** | 77 x 21 x 20 mm | na dole, za dolnym rzędem | 16,5-36,5 mm |
| **TP4056 (USB-C)** | 27,5 x 17 mm | lewy górny róg, gniazdo w lewej ścianie | 17,5-22,5 mm |
| **SIM800L** | 23 x 25 mm (+ piny z wtykami) | prawy górny róg, elementy do dna | 14,2-36,1 mm |
| Antena SIM800L (sprężynka) | ok. 17 x 6 mm | w prawo od SIM800L | 30,1-36,1 mm |
| Kondensatory 2 x 1000 µF | śr. 10 x 16 mm, na leżąco | obok SIM800L | 16-26 mm |
| DS3231 mini | 22 x 15 x 12 mm | u góry, środek | 16-28 mm |
| Głośnik 8 Ω | śr. 28 x 5 mm | przy dnie, obok koszyczka 18650 (prawy dół), pod kratką | 31,5-36,5 mm |
| **Enkoder KY-040** | płytka 32 x 19 mm | przy prawej ścianie, oś przez ścianę (M7) | 16-35 mm |
| Przycisk zasilania 6 x 6 | na kawałku płytki 12 x 12 | pod górną ścianą, z lewej | 21-31 mm |
| Mikrofon | śr. 9,7 mm | z lewej strony frontu, pod listwą ekranu (otwór 1,6 mm) | 2-8,8 mm |

### Otwory w ścianach (liczone od części)

| Ściana | Otwór | Po co |
| --- | --- | --- |
| lewa | 2 x 11 x 5 mm | USB-C ESP32: **COM** (wgrywanie, konsola, zasilanie) i USB |
| lewa | 11 x 5 mm | USB-C ładowania ogniwa (TP4056) |
| prawa | śr. 7,4 mm | gwint M7 enkodera; gałka na zewnątrz |
| góra | 5 x 5 mm | przycisk zasilania |
| dno tyłu | kratka nad głośnikiem | dzwonek i głos rozmówcy |
| dół frontu | 6 szczelin z v2.2 | przewiew i dźwięk |

Wycięcia ścian z v2.2 (2 na górze, 2 z lewej) zastąpiłem otworami wynikającymi z położenia części. Ich przeznaczenia w v2.2 nie znam - jeśli któreś miało konkretną funkcję, napisz, dołożę.

### Zmierz swoje moduły

Moduły z Allegro różnią się między sprzedawcami. Popraw sekcję `komponenty prototypu` na początku `zeano_v3.scad`, a model przeliczy otwory i sprawdzi kolizje. Wymiary możesz też podać mi.

| Parametr | Co zmierzyć | Teraz w modelu |
| --- | --- | --- |
| `esp`, `esp_usb_dy` | płytka ESP32; środki gniazd USB-C od osi płytki | 69 x 25,5; -6,3 / +6,3 |
| `tp` | płytka TP4056 | 27,5 x 17 |
| `bat` | koszyczek 18650 | 77 x 21 x 20 |
| `sim` | płytka SIM800L | 23 x 25 |
| `enk`, `enk_wys` | płytka enkodera; od ściany do tylnej strony płytki | 32 x 19; 9 |
| `rtc` | DS3231 z baterią | 22 x 15 x 12 |
| `gl_d`, `gl_h` | głośnik: średnica i grubość | 28 x 5 |
| `aktywny_off` | ekran: od lewego-dolnego rogu płytki do lewego-dolnego rogu **świecącego obrazu** | 8 / 7 (zmierzone) - od tego zależy okno |
| `rama_lewo`, `rama_dol` | tylko dla `ekran_montaz = "w_otworze"`: od lewej/dolnej krawędzi płytki do szklanej ramki | nie zmierzone |
| `lewy_zapas` | pas przy lewej ścianie | 18 mm (listwa kątowa + Dupont); przy przewodach lutowanych wystarczy 8 |

## Pliki

| Plik | Druk |
| --- | --- |
| **`test_ekranu.stl`** | **wydrukuj najpierw**: próbka okna i kątowników ekranu, ok. 20 min |
| `przod_prototyp.stl` / `przod_docelowy.stl` | frontem w dół, bez podpór |
| `tyl_prototyp.stl` / `tyl_docelowy.stl` | dnem w dół, bez podpór |
| `przyciski.stl` | 6 nasadek, wierzchem w dół (wspólne dla obu wariantów) |
| `galka.stl` | gałka enkodera (śr. 22 mm, żebrowana, ze znacznikiem): czołem w dół, bez podpór. Oś KY-040 6 mm z płaskim ścięciem; z tyłu wgłębienie na nakrętkę M7. Z gałką prototyp ma 141 mm szerokości |
| **`zeano_v3_prototyp.3mf`** | front, tył, nasadki i gałka jako 4 osobne obiekty, już ułożone do druku na stole 220 x 220 mm (front i tył obrócone obok siebie) (Creality Print, Orca, Bambu Studio) |

Podgląd 3D w przeglądarce (obracanie, bez tyłu, rozsunięta, moduły w środku): `podglad3d/index.html`. Pliki podglądu i 3MF odtwarza `python3 eksport.py` po każdej zmianie modelu.

**Druk:** PETG albo PLA, warstwa 0,2 mm, 3 obrysy, wypełnienie 25%. Nasadki warstwą 0,12 mm, wtedy znaki dotykowe wychodzą wyraźnie.

![Tył od środka](tyl.png)

## Składanie prototypu

1. **Nasadki** włóż od środka frontu.
2. **Ekran:** przylutuj listwę **kątową** (piny w lewo, równolegle do płytki). Na brzeg szklanej ramki (poza świecącym obrazem) naklej cienką taśmę piankową. Włóż moduł szkłem do płyty frontu, między kątowniki; obraz ma wypaść równo w oknie. W prototypie miejsce na dociski z tyłu zajmują moduły, więc **przyklej płytkę do kątowników klejem na gorąco w 3 narożnikach**.
3. **Przyciski 12 x 12** przylutuj do dwóch pasków płytki uniwersalnej w położeniach otworów (środek obudowy w 0,0, patrząc od frontu):
   - prawa kolumna: x 49,3, y 28,6 / 9,5 / -9,6;
   - dolny rząd: y -29,7, x -33,3 / 0 / 33,3.

   W pasku prawej kolumny **zetnij prawy górny róg** (około 8 x 8 mm), bo jest tam słupek wkrętu.
4. **Dolny pasek** przykręć dwoma wkrętami **M2 x 6** do słupków za skrajnymi przyciskami. Prawa kolumna leży na półce, a docisk z tyłu przytrzyma ją po zamknięciu.
5. **Tył:**
   - koszyczek 18650 na taśmie dwustronnej przy dolnej ścianie, za niską listwą w dnie;
   - ESP32 elementami do dna, gniazdami USB-C w otwory lewej ściany, górną krawędzią przy dwóch prowadnicach. Drugi koniec płytki opiera się o **ogranicznik** w dnie: przy wkładaniu wtyczki USB-C płytka nie ucieknie w głąb;
   - SIM800L w prawym górnym rogu;
   - TP4056 gniazdem w otwór lewej ściany, przyklejony klejem na gorąco (gniazdo musi wytrzymać wkładanie wtyczki; ogranicznika nie ma, bo obok stoi DS3231);
   - enkoder gwintem przez prawą ścianę, przykręcony nakrętką;
   - głośnik nad kratką (klej albo taśma piankowa).
6. **Przewody** według [pinoutu](../pinout/pinout.png). Kondensatory 1000 µF przylutuj tuż przy SIM800L.
7. Zamknij tył 4 wkrętami M3 x 28 (wariant docelowy: M3 x 12).

## Polecenia

```
openscad -D 'czesc="test_ekranu"' -o test_ekranu.stl zeano_v3.scad
openscad -D 'czesc="przod"' -D 'wariant="prototyp"' -o przod_prototyp.stl zeano_v3.scad
openscad -D 'czesc="tyl"' -D 'wariant="prototyp"' -o tyl_prototyp.stl zeano_v3.scad
openscad -D 'czesc="przod"' -D 'wariant="docelowy"' -o przod_docelowy.stl zeano_v3.scad
openscad -D 'czesc="tyl"' -D 'wariant="docelowy"' -o tyl_docelowy.stl zeano_v3.scad
openscad -D 'czesc="przyciski"' -o przyciski.stl zeano_v3.scad
openscad -D 'czesc="galka"' -o galka.stl zeano_v3.scad
openscad -D 'czesc="wnetrze"' --imgsize=1400,1000 -o wnetrze.png zeano_v3.scad   # bez tyłu, z modułami
python3 uklad.py                                                                  # rysunek rozmieszczenia
```
