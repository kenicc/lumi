# Obudowa LUMI v3 (styl lumi_p_v2.2, wymiary od części)

![Widok od frontu](front.png)

![Złożenie](podglad.png)

Model `lumi_v3.scad` (OpenSCAD) przenosi projekt **lumi_p_v2.2** (Creality Print, 23.11.2026) i dopasowuje go do części. Pinout wszystkich modułów: [../pinout/pinout.png](../pinout/pinout.png).

## Wersja z 02.12: większa z lewej, wszystkie komponenty w środku

![Rozmieszczenie części](uklad.png)

Rysunek powstaje z tych samych liczb co model (`python3 uklad.py`). OpenSCAD sam sprawdza:
- czy części nie nachodzą na siebie, na słupki wkrętów, dociski ani paski z przyciskami;
- czy nic nie wystaje przez ściany;
- czy otwór nie wypada na łączeniu frontu z tyłem.

Gdy coś jest nie tak, w konsoli pojawia się `UWAGA: ...`.

| Wariant | Wymiary | Co w środku |
| --- | --- | --- |
| **prototyp** | **126 x 80 x 37 mm** | moduły z Allegro: ESP32 na goldpinach, SIM800L, 18650, TP4056, enkoder, DS3231 |
| docelowy | 108 x 80 x 22,5 mm | własna płytka PCB i płaski akumulator (bez zapasu z lewej) |

**Dlaczego szersza z lewej (+18 mm w prototypie):** listwa 9 pinów ekranu jest przy lewej krawędzi płytki. Wtyki Dupont wbite prosto w tył weszłyby w przewody ESP32. Dlatego w prototypie listwa jest kątowa (piny w lewo), a wtyki leżą płasko w pasie przy lewej ścianie. Wystarcza też miejsca na gniazda USB-C w lewej ścianie.

### Gdzie co leży (patrząc od frontu)

| Część | Wymiary przyjęte w modelu | Położenie | Głębokość od frontu |
| --- | --- | --- | --- |
| Ekran 2,8" ST7789 | płytka 81 x 55, moduł 7 mm | za oknem | 0,5-7,5 mm |
| Listwa ekranu (kątowa + Dupont) | 16 mm w lewo od płytki | pas przy lewej ścianie | 6-9 mm |
| Paski z przyciskami 12 x 12 | płytka uniwersalna | prawa kolumna i dolny rząd | 11-15 mm |
| **YD-ESP32-S3** | 69 x 25,5 mm | środek-lewo, USB-C w lewej ścianie | elementy do dna, piny z wtykami w stronę frontu: 12,5-34 mm |
| **Ogniwo 18650 w koszyczku** | 77 x 21 x 20 mm | na dole, za dolnym rzędem | 15-35 mm |
| **TP4056 (USB-C)** | 27,5 x 17 mm | lewy górny róg, gniazdo w lewej ścianie | 17-22 mm |
| **SIM800L** | 23 x 25 mm (+ piny z wtykami) | prawy górny róg, elementy do dna | 13,5-35 mm |
| Antena SIM800L (sprężynka) | ok. 17 x 6 mm | w prawo od SIM800L | 29-35 mm |
| Kondensatory 2 x 1000 µF | śr. 10 x 16 mm, na leżąco | obok SIM800L | 14,5-24,5 mm |
| DS3231 mini | 22 x 15 x 12 mm | u góry, środek | 14,5-26,5 mm |
| Głośnik 8 Ω | śr. 28 x 5 mm | przy dnie, prawa część, pod kratką | 30-35 mm |
| **Enkoder KY-040** | płytka 32 x 19 mm | przy prawej ścianie, oś przez ścianę (M7) | 15,5-34,5 mm |
| Przycisk zasilania 6 x 6 | na kawałku płytki 12 x 12 | pod górną ścianą, z lewej | 20-32 mm |
| Mikrofon | śr. 9,7 mm | za otworem obok prawej kolumny | 2-9 mm |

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

Moduły z Allegro różnią się między sprzedawcami. Popraw sekcję `komponenty prototypu` na początku `lumi_v3.scad`, a model przeliczy otwory i sprawdzi kolizje. Wymiary możesz też podać mi.

| Parametr | Co zmierzyć | Teraz w modelu |
| --- | --- | --- |
| `esp`, `esp_usb_dy` | płytka ESP32; środki gniazd USB-C od osi płytki | 69 x 25,5; -6,3 / +6,3 |
| `tp` | płytka TP4056 | 27,5 x 17 |
| `bat` | koszyczek 18650 | 77 x 21 x 20 |
| `sim` | płytka SIM800L | 23 x 25 |
| `enk`, `enk_wys` | płytka enkodera; od ściany do tylnej strony płytki | 32 x 19; 9 |
| `rtc` | DS3231 z baterią | 22 x 15 x 12 |
| `gl_d`, `gl_h` | głośnik: średnica i grubość | 28 x 5 |
| `aktywny_off`, `rama` | ekran: położenie obrazu i ramka | 8 / 7; 70 x 50 (zmierzone) |
| `lewy_zapas` | pas przy lewej ścianie | 18 mm (listwa kątowa + Dupont); przy przewodach lutowanych wystarczy 8 |

## Pliki

| Plik | Druk |
| --- | --- |
| `przod_prototyp.stl` / `przod_docelowy.stl` | frontem w dół, bez podpór |
| `tyl_prototyp.stl` / `tyl_docelowy.stl` | dnem w dół, bez podpór |
| `przyciski.stl` | 6 nasadek, wierzchem w dół (wspólne dla obu wariantów) |
| `galka.stl` | gałka enkodera (śr. 22 mm, żebrowana, ze znacznikiem): czołem w dół, bez podpór. Oś KY-040 6 mm z płaskim ścięciem; z tyłu wgłębienie na nakrętkę M7. Z gałką prototyp ma 141 mm szerokości |
| **`lumi_v3_prototyp.3mf`** | front, tył, nasadki i gałka jako 4 osobne obiekty, już ułożone do druku na stole 220 x 220 mm (Creality Print, Orca, Bambu Studio) |

Podgląd 3D w przeglądarce (obracanie, bez tyłu, rozsunięta, moduły w środku): `podglad3d/index.html`. Pliki podglądu i 3MF odtwarza `python3 eksport.py` po każdej zmianie modelu.

**Druk:** PETG albo PLA, warstwa 0,2 mm, 3 obrysy, wypełnienie 25%. Nasadki warstwą 0,12 mm, wtedy znaki dotykowe wychodzą wyraźnie.

![Tył od środka](tyl.png)

## Składanie prototypu

1. **Nasadki** włóż od środka frontu.
2. **Ekran:** przylutuj listwę **kątową** (piny w lewo, równolegle do płytki). Włóż moduł ramką w otwór frontu, między kątowniki, płytką na podkładki. W prototypie miejsce na dociski z tyłu zajmują moduły, więc **przyklej płytkę do podkładek klejem na gorąco w 3 narożnikach**.
3. **Przyciski 12 x 12** przylutuj do dwóch pasków płytki uniwersalnej w położeniach otworów (środek obudowy w 0,0, patrząc od frontu):
   - prawa kolumna: x 49,3, y 28,6 / 9,5 / -9,6;
   - dolny rząd: y -29,7, x -33,3 / 0 / 33,3.

   W pasku prawej kolumny **zetnij prawy górny róg** (około 8 x 8 mm), bo jest tam słupek wkrętu.
4. **Dolny pasek** przykręć dwoma wkrętami **M2 x 6** do słupków za skrajnymi przyciskami. Prawa kolumna leży na półce, a docisk z tyłu przytrzyma ją po zamknięciu.
5. **Tył:**
   - koszyczek 18650 na taśmie dwustronnej przy dolnej ścianie;
   - ESP32 elementami do dna, gniazdami USB-C w otwory lewej ściany;
   - SIM800L w prawym górnym rogu;
   - TP4056 gniazdem w otwór lewej ściany;
   - enkoder gwintem przez prawą ścianę, przykręcony nakrętką;
   - głośnik nad kratką (klej albo taśma piankowa).
6. **Przewody** według [pinoutu](../pinout/pinout.png). Kondensatory 1000 µF przylutuj tuż przy SIM800L.
7. Zamknij tył 4 wkrętami M3 x 28.

## Polecenia

```
openscad -D 'czesc="przod"' -D 'wariant="prototyp"' -o przod_prototyp.stl lumi_v3.scad
openscad -D 'czesc="tyl"' -D 'wariant="prototyp"' -o tyl_prototyp.stl lumi_v3.scad
openscad -D 'czesc="przod"' -D 'wariant="docelowy"' -o przod_docelowy.stl lumi_v3.scad
openscad -D 'czesc="tyl"' -D 'wariant="docelowy"' -o tyl_docelowy.stl lumi_v3.scad
openscad -D 'czesc="przyciski"' -o przyciski.stl lumi_v3.scad
openscad -D 'czesc="galka"' -o galka.stl lumi_v3.scad
openscad -D 'czesc="wnetrze"' --imgsize=1400,1000 -o wnetrze.png lumi_v3.scad   # bez tyłu, z modułami
python3 uklad.py                                                                  # rysunek rozmieszczenia
```
