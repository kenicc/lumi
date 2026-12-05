// Zeano Pocket - obudowa v3 na podstawie projektu zeano_p_v2.2 (Creality Print, 23.11.2026)
// Styl (narożniki, faza frontu, ściany, otwory przycisków, tył z kołnierzem) z v2.2; wymiary liczone
// od części. Wersja z 02.12: zapas z lewej strony na listwę ekranu i przewody oraz pełna lista
// komponentów prototypu z kontrolą kolizji - otwory w ścianach wynikają z położenia części.
//
// Układ "patrząc od frontu": x w prawo, y w górę, środek frontu w (0,0). Głębokość z liczona OD FRONTU
// (front z = 0, dno tyłu z = przod_h + tyl_h). Te same liczby rysuje tools/uklad.py (rysunek wnętrza).
// Eksport: openscad -D 'czesc="przod"' -o przod.stl zeano_v3.scad
//          (przod | tyl | przyciski | zlozenie | wnetrze)

czesc = "zlozenie";
wariant = "prototyp";            // "prototyp": moduły z Allegro, głęboki tył | "docelowy": własna płytka, tył 7,5 mm
$fn = 56;
prototyp = wariant == "prototyp";
// zapas_kolizji: części mogą być o tyle większe niż w tabeli (z każdej strony), a dalej się zmieszczą
zapas_kolizji = 1.0;

// ---------- moduł ekranu (Allegro, oferta 18880632600) ----------
ekran_pcb = [81.0, 55.0];        // płytka modułu, poziomo, piny po lewej
ekran_pcb_t = 1.6;
ekran_lcd_t = 4.2;               // od wierzchu płytki do wierzchu szkła
ekran_modul_h = 7.0;             // cały moduł (z aukcji)
aktywny = [57.6, 43.2];          // świecący obraz 2,8" 320x240
aktywny_off = [8.0, 7.0];        // zmierzone: lewy-dolny róg obrazu od lewego-dolnego rogu płytki (C, D)
rama = [70.0, 50.0];             // zmierzone: szkło z obramowaniem
// Mocowanie ekranu:
// "za_plyta" (domyślnie): szkło leży ZA płytą frontu, okno = obraz + margines. Nie zależy od tego,
//   gdzie na płytce leży ramka (tego nie zmierzyliśmy) - liczy się tylko położenie obrazu (C, D).
// "w_otworze": ramka wchodzi w otwór, szkło prawie równo z frontem (ładniej, ale trzeba zmierzyć
//   rama_lewo i rama_dol: od lewej i dolnej krawędzi płytki do krawędzi szklanej ramki).
ekran_montaz = "za_plyta";
rama_lewo = -1; rama_dol = -1;   // -1 = nie zmierzone (wtedy ramka na środku obrazu - zgadywane)
rama_luz = 0.6;                  // w_otworze: luz ramki w otworze z każdej strony (druk FDM)
szklo_wglebienie = 0.5;          // w_otworze: wierzch szkła pod powierzchnią frontu
okno_margines = 1.5;             // za_plyta: okno większe od obrazu z każdej strony (tolerancja C/D)
okno_faza = 1.2;                 // za_plyta: faza okna od frontu - krawędź nie zasłania obrazu z boku
pianka = 0.5;                    // za_plyta: taśma piankowa między szkłem a płytą
ekran_otwory = [];               // puste = mocowanie bez otworów (kątowniki + dociski)
ekran_otwor_d = 2.2;
pcb_luz = 1.0;                   // płytka ekranu do ścian i kołnierzy przycisków
kat_luz = 0.8;                   // płytka ekranu do narożnych kątowników (płytki z Allegro mają +-0,5 mm)
// Listwa 9 pinów przy lewej krawędzi płytki. Prototyp: goldpiny KĄTOWE skierowane w lewo, wtyki
// żeńskie Dupont leżą płasko w pasie przy lewej ścianie (prosto w tył weszłyby w przewody ESP32).
listwa_x = 1.3;                  // oś pinów od lewej krawędzi płytki
listwa_n = 9;
dupont_dl = 14 + 2.5;            // wtyk 14 mm + plastik listwy
// Zapas z lewej: prototyp mieści listwę kątową z wtykami Dupont; docelowa płytka ma złącze taśmowe.
// = wtyk Dupont z listwą + zapas kolizji + 0,3 mm do ściany (wynika z części, nie zaokrąglony)
lewy_zapas = prototyp ? dupont_dl - listwa_x + zapas_kolizji + 0.3 : 0;

// ---------- styl i przyciski z projektu v2.2 ----------
// prototyp wyższy o 6 mm: moduły z Allegro mają rozrzut wymiarów, lepiej za duża niż za mała
// Wysokość i głębokość prototypu: najmniejsze, przy których wszystko się mieści z zapasem -
// wyszukuje je minimalizuj.py (próbuje coraz mniejsze i sprawdza kolizje tego modelu)
H_prototyp = 79;
tyl_h_prototyp = 23.5;
H = prototyp ? H_prototyp : 80; R = 8;
przod_h = 15;
plyta = 2.0;
sciana = 1.8;                    // ściany frontu
sciana_tylu = 2.7;
kol_w = 19.0; kol_h = 16.13;     // otwory prawej kolumny
dol_w = 30.33; dol_h = 14.0;     // otwory dolnego rzędu
przerwa = 3.0;
kolnierz_wysieg = 1.0;

// ---------- układ liczony od części ----------
W = ceil(2 * sciana + lewy_zapas + pcb_luz + ekran_pcb[0] + pcb_luz + kolnierz_wysieg + kol_w + kolnierz_wysieg + pcb_luz);
pcb_x0 = -W / 2 + sciana + lewy_zapas + pcb_luz;   // lewa krawędź płytki ekranu
pcb_y1 = H / 2 - sciana - pcb_luz;
pcb_y0 = pcb_y1 - ekran_pcb[1];
za_plyta = ekran_montaz == "za_plyta";
aktywny_c = [pcb_x0 + aktywny_off[0] + aktywny[0] / 2, pcb_y0 + aktywny_off[1] + aktywny[1] / 2];
rama_c = rama_lewo >= 0 && rama_dol >= 0 ? [pcb_x0 + rama_lewo + rama[0] / 2, pcb_y0 + rama_dol + rama[1] / 2] : aktywny_c;
okno = za_plyta ? [aktywny[0] + 2 * okno_margines, aktywny[1] + 2 * okno_margines] : [rama[0] + 2 * rama_luz, rama[1] + 2 * rama_luz];
okno_c = za_plyta ? aktywny_c : rama_c;
szklo_z = za_plyta ? plyta + pianka : szklo_wglebienie;   // przód szkła od frontu
pcb_z = szklo_z + ekran_lcd_t;                       // przednia powierzchnia płytki ekranu od frontu
ekran_tyl = szklo_z + ekran_modul_h;        // tył modułu ekranu
kol_x = pcb_x0 + ekran_pcb[0] + pcb_luz + kolnierz_wysieg + kol_w / 2;
kol_y0 = H / 2 - sciana - pcb_luz - kolnierz_wysieg - kol_h / 2;
kol_y = [for (i = [0 : 2]) kol_y0 - i * (kol_h + przerwa)];
dol_y = -H / 2 + sciana + pcb_luz + kolnierz_wysieg + dol_h / 2;
dol_x = [for (i = [-1 : 1]) i * (dol_w + przerwa)];           // Muzyka, Dom, Dzwoń (wyśrodkowane na obudowie)
// Mikrofon w wolnym pasie z lewej strony frontu, pod listwą ekranu (między prawą kolumną a dolnym
// rzędem jest tylko ok. 1 mm - kapsuła 9,7 mm się tam nie mieści). Prototyp nie ma diody, więc bez otworu.
mik_d = 9.7;
listwa_y0 = (pcb_y0 + pcb_y1) / 2 - listwa_n * 2.54 / 2;
mikrofon = [(-W / 2 + sciana + pcb_x0) / 2, listwa_y0 - zapas_kolizji - 1 - mik_d / 2, 1.6];
sruby = [for (sx = [-1, 1], sy = [-1, 1]) [sx * (W / 2 - 3.9), sy * (H / 2 - 3.9)]];
r_otwor = 2.7; r_okno = 0.6;
faza_frontu = 1.3;
kratka_x = [16.7, 21.7, 26.7, 31.7, 36.7, 41.7]; kratka_w = 2.4; kratka_z = 10.4; kratka_h = 5.8;
tyl_v22 = 7.5;
kolnierz_tylu = 1.39;
// Złączenie frontu z tyłem: luzy celowo duże - lepiej lekki luz niż części, które się nie złożą
// (ustawienie trzymają 4 wkręty M3, nie wcisk kołnierza)
luz_tylu = 0.7;                  // kołnierz tyłu do ścian frontu, z każdej strony (było 0,2, potem 0,4)
luz_slupka = 1.2;                // kołnierz tyłu do słupków wkrętów frontu (do 05.12 nachodził na nie o 0,8 mm)
faza_kolnierza = 0.8;            // ścięcie górnej krawędzi kołnierza - naprowadza go do frontu
luz_kolnierza = 1.0;             // kołnierz omija o tyle każdą część w swojej strefie (paski przycisków, moduły)

tyl_h = prototyp ? tyl_h_prototyp : tyl_v22;   // prototyp: ESP32 na goldpinach z wtykami, 18650, enkoder
tyl_dno = 2.0;
GL = przod_h + tyl_h;            // cała grubość
z_dno = GL - tyl_dno;            // wewnętrzna powierzchnia dna tyłu (od frontu)
luz = 0.5;                       // luz nasadki w otworze z każdej strony (druk FDM: otwory wychodzą mniejsze)
wystaje = 1.6;
kolnierz = 1.4;
sw_h = 7.3;                      // przycisk 12x12 THT: od płytki do wierzchu popychacza
pcb_t = 1.6;
nozki = 2.5;                     // lutowie i nóżki przycisków za płytką uniwersalną
plytka_z = plyta + kolnierz + sw_h;   // przednia powierzchnia pasków z przyciskami
pasek_tyl = plytka_z + pcb_t + nozki;
// paski z przyciskami (płytka uniwersalna)
kol_pasek = [kol_x - 11.5, kol_y[2] - kol_h / 2 - 2, 23, kol_y[0] - kol_y[2] + kol_h + 3];      // [x0, y0, dx, dy]
dol_zapas = prototyp ? 6 : 1;    // prototyp: miejsce na wkręty M2 na końcach paska
dol_pasek = [-(dol_x[2] + dol_w / 2 + kolnierz_wysieg + dol_zapas), dol_y - dol_h / 2 - 1.5, 2 * (dol_x[2] + dol_w / 2 + kolnierz_wysieg + dol_zapas), dol_h + 6];
// dolny pasek przykręcony do frontu dwoma wkrętami M2 za skrajnymi przyciskami (z tyłu stoi tam
// koszyczek 18650, więc dociski od dna nie mają miejsca); prawa kolumna: półka + 2 dociski
// (docelowy: bez koszyczka, więc jak wcześniej - dociski od dna między przyciskami)
dol_slupki = prototyp ? [for (s = [-1, 1]) [s * (dol_x[2] + dol_w / 2 + kolnierz_wysieg + 3), dol_y]] : [];
dol_dociski = prototyp ? [] : [[(dol_x[0] + dol_x[1]) / 2, dol_y], [(dol_x[1] + dol_x[2]) / 2, dol_y]];
// dociski prawej kolumny: między górnym a środkowym i między środkowym a dolnym przyciskiem
// (niżej, pod dolnym przyciskiem, stoi głośnik)
docisk_luz = 0.5;                // dociski pasków krótsze o tyle; szczelinę wypełnia taśma piankowa 1 mm na czubku
kol_dociski = [[kol_x + 6, (kol_y[0] + kol_y[1]) / 2], [kol_x - 3, (kol_y[1] + kol_y[2]) / 2]];

// ---------- komponenty prototypu (ZMIERZ i popraw, jeśli Twoje są inne) ----------
// [nazwa, x0, y0, z0, dx, dy, dz, kolor]; z od frontu. Wymiary typowych modułów z Allegro/AliExpress.
xl = -W / 2 + sciana_tylu;       // wewnętrzna lewa ściana tyłu
xr = W / 2 - sciana_tylu;
yt = H / 2 - sciana_tylu;
yb = -H / 2 + sciana_tylu;
esp = [69.0, 25.5];              // YD-ESP32-S3 N16R8 (klon DevKitC-1), USB-C x2 na krótkim boku
odstep = zapas_kolizji + 0.3;     // między sąsiednimi modułami
esp_y = -H / 2 + sciana_tylu + 0.3 + 21.0 + odstep;  // nad koszyczkiem 18650
// przednia powierzchnia płytki: elementy w stronę dna (2 mm od niego), piny z Dupontami w stronę frontu
esp_z = GL - tyl_dno - 2.0 - 3.2 - 1.6;
esp_usb_dy = [-6.3, 6.3];        // środki gniazd USB-C od osi płytki (COM i USB)
tp = [27.5, 17.0];               // TP4056 z USB-C
tp_y = esp_y + 25.5 + odstep; tp_z = przod_h + 2.5;   // nad ESP32; gniazdo w tylnej części
bat = [77.0, 21.0, 20.0];        // koszyczek 18650 (ogniwo 65 x 18,5)
bat_x = sruby[0][0] + 3.2 + 1.5; // obok słupka wkrętu
sim = [23.0, 25.0];              // SIM800L (płytka; gniazdo SIM i piny od spodu)
// SIM800L tuż na lewo od paska prawej kolumny: jego wtyki Dupont sięgają głębokości paska
sim_x = kol_pasek[0] - zapas_kolizji - 0.3 - sim[0];
gl_d = 28; gl_h = 5.0;           // głośnik 8 Ω 0,5 W
enk = [19.0, 32.0];              // KY-040: płytka 32 x 19 (stoi przy prawej ścianie, oś przez ścianę)
enk_c = [esp_y + 9.0, GL - tyl_dno - 1.5 - 19.0 / 2];   // środek osi: [y, z]; płytka 1,5 mm od dna
enk_wys = 9.0;                   // od ściany do tylnej strony płytki enkodera (korpus 6,5 + płytka + zapas)
// głośnik: obok koszyczka 18650 (w prawo od niego, przed enkoderem), przy dolnej ścianie -
// nad koszyczkiem zabierałby wysokość (prawa strona: głośnik + SIM800L jeden nad drugim)
gl_c = [((bat_x + bat[0] + odstep) + (xr - enk_wys - odstep)) / 2, yb + 0.3 + gl_d / 2];
rtc = [22.0, 15.0, 12.0];        // DS3231 mini z baterią
zas = [10.0, 5.5, 10.0];         // przycisk 6x6 na kawałku płytki 10 x 10 (x, y = z przyciskiem, z)
zas_x = -45.0;                   // przycisk zasilania pod górną ścianą
zas_z = przod_h + 11.0;

komponenty = [
  ["Listwa ekranu (Dupont)", pcb_x0 + listwa_x - dupont_dl, (pcb_y0 + pcb_y1) / 2 - listwa_n * 2.54 / 2, pcb_z + ekran_pcb_t, dupont_dl - listwa_x, listwa_n * 2.54, 2.6, "#444444"],
  ["ESP32-S3", xl + 0.3, esp_y, esp_z - dupont_dl, esp[0], esp[1], dupont_dl + 1.6 + 3.2, "#1f5fbf"],
  ["TP4056", xl + 0.3, tp_y, tp_z, tp[0], tp[1], 5.0, "#2e8b57"],
  ["Koszyczek 18650", bat_x, yb + 0.3, z_dno - bat[2], bat[0], bat[1], bat[2], "#d9a400"],
  ["SIM800L", sim_x, yt - 0.3 - sim[1], esp_z - dupont_dl + 1, sim[0], sim[1], z_dno - (esp_z - dupont_dl + 1) - 0.4, "#b03030"],
  ["Antena SIM800L", sim_x + sim[0], yt - 0.3 - sim[1] + 15.0, z_dno - 6.4, 17.0, 6.0, 6.0, "#b06060"],
  ["Kondensatory 2x1000uF", sim_x - 18.5, yt - 0.3 - 21.0, z_dno - 20.5, 16.0, 21.0, 10.0, "#5a3d8a"],
  ["DS3231", sim_x - 18.5 - 3 - rtc[0], yt - 0.3 - rtc[1], z_dno - 20.5, rtc[0], rtc[1], rtc[2], "#7a7a7a"],
  ["Przycisk zasilania", zas_x - zas[0] / 2, yt - zas[1], zas_z - zas[2] / 2, zas[0], zas[1], zas[2], "#999999"],
  ["Glosnik", gl_c[0] - gl_d / 2, gl_c[1] - gl_d / 2, z_dno - gl_h, gl_d, gl_d, gl_h, "#303030", "o"],  // "o" = okrągły
  ["Mikrofon", mikrofon[0] - mik_d / 2, mikrofon[1] - mik_d / 2, plyta, mik_d, mik_d, 6.8, "#222222"],
  ["Enkoder KY-040", xr - enk_wys, enk_c[0] - enk[1] / 2, enk_c[1] - enk[0] / 2, enk_wys, enk[1], enk[0], "#5a6a7a"],
];
// Ustalenie modułów w tyle obudowy (z = od frontu). Gniazda USB-C są w lewej ścianie, więc wkładanie
// wtyczki pcha płytkę w głąb - ogranicznik na drugim końcu ESP32 przejmuje tę siłę.
esp_x1 = xl + 0.3 + esp[0];
esp_oparcie_z = esp_z + 0.6;      // ogranicznik obejmuje 0,6 mm krawędzi płytki
mocowania = prototyp ? [
  ["Ogranicznik ESP32", esp_x1 + 0.4, esp_y + 3, esp_oparcie_z, 1.6, esp[1] - 6, z_dno - esp_oparcie_z, "#bbbbbb"],
  ["Prowadnica ESP32", xl + 0.3 + 10, esp_y + esp[1] + 0.4, esp_oparcie_z, 6, 1.2, z_dno - esp_oparcie_z, "#bbbbbb"],
  ["Prowadnica ESP32", esp_x1 - 8, esp_y + esp[1] + 0.4, esp_oparcie_z, 6, 1.2, z_dno - esp_oparcie_z, "#bbbbbb"],
  // niska listwa między koszyczkiem a ESP32: przechodzi pod elementami ESP32
  ["Listwa 18650", bat_x + 5, yb + 0.3 + bat[1] + 0.1, z_dno - 1.8, bat[0] - 10, 1.0, 1.8, "#bbbbbb"],
] : [];
// stałe elementy obudowy i przedniej strony (też nie mogą kolidować z komponentami)
struktury = concat(
  [["Modul ekranu", pcb_x0, pcb_y0, szklo_z, ekran_pcb[0], ekran_pcb[1], ekran_modul_h, "#111111"],
   ["Pasek kolumny", kol_pasek[0], kol_pasek[1], plytka_z, kol_pasek[2], kol_pasek[3], pcb_t + nozki, "#3c7a3c"],
   ["Pasek dolny", dol_pasek[0], dol_pasek[1], plytka_z, dol_pasek[2], dol_pasek[3], pcb_t + nozki, "#3c7a3c"],
   ],
  // przyciski: nasadka w otworze + przycisk 12 x 12 do paska (żeby nic za frontem na nie nie wpadło)
  [for (y = kol_y) ["Przycisk", kol_x - kol_w / 2 - kolnierz_wysieg, y - kol_h / 2 - kolnierz_wysieg, plyta, kol_w + 2 * kolnierz_wysieg, kol_h + 2 * kolnierz_wysieg, plytka_z - plyta, "#888888"]],
  [for (x = dol_x) ["Przycisk", x - dol_w / 2 - kolnierz_wysieg, dol_y - dol_h / 2 - kolnierz_wysieg, plyta, dol_w + 2 * kolnierz_wysieg, dol_h + 2 * kolnierz_wysieg, plytka_z - plyta, "#888888"]],
  [for (s = sruby) ["Slupek wkretu", s[0] - 3.2, s[1] - 3.2, 0, 6.4, 6.4, GL, "#cccccc"]],
  [for (p = kol_dociski) ["Docisk kolumny", p[0] - 2.5, p[1] - 2.5, plytka_z + pcb_t, 5, 5, GL - plytka_z - pcb_t, "#cccccc"]],
  [for (p = dol_slupki) ["Slupek paska", p[0] - 2.75, p[1] - 2.75, plyta, 5.5, 5.5, plytka_z - plyta, "#cccccc"]],
  mocowania
);
wszystko = concat(komponenty, struktury);

// otwory w ścianach z położenia części: [ściana, wzdłuż ściany, z od frontu, długość, wysokość]
esp_usb_z = esp_z + 1.6 + 1.6;
otwory = prototyp ? concat(
  // z zapasem: wtyczka USB-C ma ok. 12 x 6,5 mm, a położenie gniazd na płytkach różni się o 1-2 mm
  [for (d = esp_usb_dy) ["lewa", esp_y + esp[1] / 2 + d, esp_usb_z, 13.0, 7.0]],   // USB-C ESP32 (COM i USB)
  [["lewa", tp_y + tp[1] / 2, tp_z + 1.2 + 1.6, 13.0, 7.0],                     // ładowanie TP4056
   ["gora", zas_x, zas_z, 6.0, 6.0]]                                             // przycisk zasilania
) : [];
enk_otwor = 7.8;                 // gwint M7 enkodera
// gałka enkodera do druku: duża i żebrowana (łatwo chwycić), z tyłu wgłębienie na nakrętkę M7
galka_d = 22; galka_h = 14;
os_d = 6.2; os_plaska = 4.7;     // oś KY-040: 6 mm z płaskim ścięciem (4,5 mm), z luzem do druku
os_gl = 10;                      // jak głęboko wchodzi oś
nakretka_d = 12.5; nakretka_h = 3.5;
odsuniecie = 0.8;                // gałka nie trze o ścianę

module zaokr2d(size, r) { offset(r) offset(-r) square(size, center = true); }
module skorupa(h, w, hh, r) { linear_extrude(h) zaokr2d([w, hh], r); }
// jak skorupa, ale górna krawędź ścięta o f (do kołnierza, który wchodzi w drugą część)
module skorupa_faza(h, w, hh, r, f) {
  hull() {
    linear_extrude(h - f) zaokr2d([w, hh], r);
    translate([0, 0, h - 0.01]) linear_extrude(0.01) zaokr2d([w - 2 * f, hh - 2 * f], max(r - f, 0.5));
  }
}
module skorupa_frontu(h) {
  hull() {
    linear_extrude(0.01) zaokr2d([W - 2 * faza_frontu, H - 2 * faza_frontu], R - faza_frontu);
    translate([0, 0, faza_frontu]) linear_extrude(h - faza_frontu) zaokr2d([W, H], R);
  }
}

module szczelina(dlugosc, wys) {  // otwór o zaokrąglonych końcach, oś Y = wzdłuż ściany, przez ścianę wzdłuż X
  hull() for (s = [-1, 1]) translate([0, s * max(dlugosc - wys, 0) / 2, 0]) rotate([0, 90, 0]) cylinder(h = 10, d = wys, center = true);
}

// wszystkie otwory w ścianach w układzie "od frontu" - wycinane z frontu i z tyłu
module otwory_scian() {
  for (o = otwory) {
    sc = o[0]; c = o[1]; z = o[2]; d = o[3]; h = o[4];
    if (sc == "lewa") translate([-W / 2, c, z]) szczelina(d, h);
    if (sc == "prawa") translate([W / 2, c, z]) szczelina(d, h);
    if (sc == "gora") translate([c, H / 2, z]) rotate([0, 0, 90]) szczelina(d, h);
    if (sc == "dol") translate([c, -H / 2, z]) rotate([0, 0, 90]) szczelina(d, h);
  }
  if (prototyp) translate([W / 2, enk_c[0], enk_c[1]]) rotate([0, 90, 0]) cylinder(h = 12, d = enk_otwor, center = true);
  for (x = kratka_x) translate([x, -H / 2 + sciana / 2, kratka_z]) rotate([0, 0, 90]) szczelina(kratka_h, kratka_w);
}

// ---------- front (układ od frontu; do druku odbity, frontem w dół) ----------
module przod_uklad() {
  difference() {
    union() {
      difference() {
        skorupa_frontu(przod_h);
        translate([0, 0, plyta]) skorupa(przod_h, W - 2 * sciana, H - 2 * sciana, R - sciana);
      }
      for (s = sruby) translate([s[0], s[1], przod_h - 6]) cylinder(h = 6, d = 6.4);
      // półka pod prawą kolumnę (bez narożnika ze słupkiem wkrętu) i pod dolny pasek
      kol_dol = kol_y[2] - kol_h / 2 - 2; kol_gora = kol_y[0] + kol_h / 2 + 1;
      translate([W / 2 - sciana - 2.2, kol_dol, plytka_z - 3]) cube([2.2, kol_gora - kol_dol - 6, 3]);
      translate([-(W / 2 - 9), -H / 2 + sciana, plytka_z - 3]) cube([W - 18, 2.2, 3]);
      // słupki pod wkręty M2 dolnego paska
      for (p = dol_slupki) translate([p[0], p[1], plyta]) cylinder(h = plytka_z - plyta, d = 5.5);
      // moduł ekranu: słupki (gdy znane otwory) albo narożne kątowniki
      for (o = ekran_otwory) translate([pcb_x0 + o[0], pcb_y0 + o[1], plyta]) cylinder(h = pcb_z - plyta, d = 5.5);
      if (len(ekran_otwory) == 0)
        for (cx = [0, 1], cy = [0, 1]) {
          x = pcb_x0 + cx * ekran_pcb[0]; y = pcb_y0 + cy * ekran_pcb[1];
          sx = cx == 0 ? -1 : 1; sy = cy == 0 ? -1 : 1;
          h = pcb_z + ekran_pcb_t - plyta;
          px = x - sx * 1.5; py = y - sy * 1.5;
          wolne = abs(px - okno_c[0]) > okno[0] / 2 + 1.25 || abs(py - okno_c[1]) > okno[1] / 2 + 1.25;
          if (wolne && !za_plyta) translate([px - 1.25, py - 1.25, plyta]) cube([2.5, 2.5, pcb_z - plyta]);  // za_plyta: szkło opiera się o płytę
          difference() {
            translate([x + sx * kat_luz, y + sy * kat_luz, plyta]) mirror([cx, 0, 0]) mirror([0, cy, 0])
              translate([-1.6, -1.6, 0]) difference() { cube([8, 8, h]); translate([1.6, 1.6, -0.1]) cube([8, 8, h + 0.2]); }
            if (cx == 1) translate([pcb_x0 + ekran_pcb[0] - 0.5, -H, 0]) cube([20, 2 * H, przod_h]);
            // lewe kątowniki z wycięciem na listwę kątową ekranu
            if (cx == 0) translate([x - 10, (pcb_y0 + pcb_y1) / 2 - listwa_n * 2.54 / 2 - 1, plyta]) cube([12, listwa_n * 2.54 + 2, przod_h]);
          }
        }
    }
    translate([okno_c[0], okno_c[1], -0.1]) linear_extrude(plyta + 0.2) zaokr2d(okno, r_okno);
    if (za_plyta) translate([okno_c[0], okno_c[1], 0]) hull() {  // faza: okno szersze od frontu
      translate([0, 0, -0.1]) linear_extrude(0.1) zaokr2d([okno[0] + 2 * okno_faza, okno[1] + 2 * okno_faza], r_okno + okno_faza);
      translate([0, 0, okno_faza]) linear_extrude(0.01) zaokr2d(okno, r_okno);
    }
    for (y = kol_y) translate([kol_x, y, -0.1]) linear_extrude(plyta + 0.2) zaokr2d([kol_w, kol_h], r_otwor);
    for (x = dol_x) translate([x, dol_y, -0.1]) linear_extrude(plyta + 0.2) zaokr2d([dol_w, dol_h], r_otwor);
    translate([mikrofon[0], mikrofon[1], -0.1]) cylinder(h = plyta + 0.2, d = mikrofon[2]);
    otwory_scian();
    for (s = sruby) translate([s[0], s[1], przod_h - 6.1]) cylinder(h = 6.2, d = 2.6);  // M3 samogwintujący
    for (p = dol_slupki) translate([p[0], p[1], plyta + 1]) cylinder(h = plytka_z, d = 1.8);  // M2 samogwintujący
    for (o = ekran_otwory) translate([pcb_x0 + o[0], pcb_y0 + o[1], plyta]) cylinder(h = ekran_lcd_t, d = ekran_otwor_d);
  }
}

module przod() { mirror([1, 0, 0]) przod_uklad(); }

// Próbka do druku przed całym frontem (ok. 20 min): fragment płyty z oknem i kątownikami ekranu.
// Włóż w nią moduł ekranu - jeśli pasuje, front też będzie pasował.
module test_ekranu() {
  mirror([1, 0, 0]) intersection() {
    przod_uklad();
    translate([pcb_x0 - kat_luz - 4, pcb_y0 - kat_luz - 4, -1]) cube([ekran_pcb[0] + 2 * kat_luz + 8, ekran_pcb[1] + 2 * kat_luz + 8, pcb_z + ekran_pcb_t + 1]);
  }
}

// ---------- tył ----------
module tyl() {
  difference() {
    union() {
      difference() {
        skorupa(tyl_h, W, H, R);
        translate([0, 0, tyl_dno]) skorupa(tyl_h, W - 2 * sciana_tylu, H - 2 * sciana_tylu, R - sciana_tylu);
      }
      difference() {
      translate([0, 0, tyl_h]) intersection() {
        difference() {
          skorupa_faza(kolnierz_tylu + 1, W - 2 * sciana - 2 * luz_tylu, H - 2 * sciana - 2 * luz_tylu, R - sciana, faza_kolnierza);
          translate([0, 0, -0.1]) skorupa(kolnierz_tylu + 1.2, W - 2 * sciana - 2 * luz_tylu - 2 * kolnierz_tylu, H - 2 * sciana - 2 * luz_tylu - 2 * kolnierz_tylu, R - sciana - 1);
          // słupki wkrętów frontu siedzą w narożnikach - kołnierz musi je omijać
          for (s = sruby) translate([s[0], s[1], -0.1]) cylinder(h = kolnierz_tylu + 1.2, d = 6.4 + 2 * luz_slupka);
        }
        union() {
          translate([0, 0, 5]) cube([W - 2 * 8, H, 10], center = true);
          translate([0, 0, 5]) cube([W, H - 2 * 6.3, 10], center = true);
        }
      }
        // kołnierz wchodzi 2,4 mm we front - tam leżą m.in. paski z przyciskami (z lutem i przewodami);
        // wycięcie wokół każdej części ze strefy kołnierza, z zapasem luz_kolnierza
        k = luz_kolnierza;
        for (c = wszystko) if (c[0] != "Slupek wkretu" && c[3] < przod_h + k && c[3] + c[6] > przod_h - kolnierz_tylu - 1 - k)
          translate([c[1] - k, c[2] - k, GL - c[3] - c[6] - k]) cube([c[4] + 2 * k, c[5] + 2 * k, c[6] + 2 * k]);
      }
      for (s = sruby) translate([s[0], s[1], 0]) cylinder(h = tyl_h, d = 6.4);
      // dociski narożników płytki ekranu
      if (len(ekran_otwory) == 0) {
        ge = GL - (pcb_z + ekran_pcb_t);
        for (cx = [0, 1], cy = [0, 1]) {
          p = [pcb_x0 + 3 + cx * (ekran_pcb[0] - 6), pcb_y0 + 3 + cy * (ekran_pcb[1] - 6)];
          if (!w_komponencie(p)) translate([p[0], p[1], 0]) cylinder(h = ge, d = 4);
        }
      }
      // mocowania modułów (ogranicznik i prowadnice ESP32, listwa koszyczka) - od dna
      for (m = mocowania) translate([m[1], m[2], GL - m[3] - m[6]]) cube([m[4], m[5], m[6]]);
      // dociski prawej kolumny
      g = GL - plytka_z - pcb_t - docisk_luz;
      for (p = concat(kol_dociski, dol_dociski)) translate([p[0], p[1], 0]) difference() { cylinder(h = g, d = 5); translate([0, 0, g - 1.5]) cylinder(h = 2, d = 2); }
    }
    for (s = sruby) translate([s[0], s[1], -0.1]) {
      cylinder(h = tyl_h + 0.2, d = 3.4);
      cylinder(h = 1.8, d1 = 6.6, d2 = 3.4);
    }
    // otwory ścian w układzie od frontu -> układ tyłu (dno na z = 0)
    translate([0, 0, GL]) mirror([0, 0, 1]) otwory_scian();
    // kratka głośnika nad głośnikiem: koncentryczne otwory
    if (prototyp) translate([gl_c[0], gl_c[1], -0.1]) {
      cylinder(h = tyl_dno + 0.2, d = 3);
      for (r = [6, 10.5], i = [0 : (r == 6 ? 5 : 9)]) rotate([0, 0, i * 360 / (r == 6 ? 6 : 10)]) translate([r, 0, 0]) cylinder(h = tyl_dno + 0.2, d = 2.6);
    } else for (i = [0 : 5]) translate([28.5, -25.2 + i * 4, -0.1]) linear_extrude(tyl_dno + 0.2) square([22, 1.6], center = true);
  }
}

// czy punkt [x, y] na głębokości z leży w którymś komponencie (dociski ekranu go omijają)
function w_komponencie(p) = len([for (c = komponenty) if (p[0] > c[1] - 2.5 && p[0] < c[1] + c[4] + 2.5 && p[1] > c[2] - 2.5 && p[1] < c[2] + c[5] + 2.5 && c[3] + c[6] > pcb_z + ekran_pcb_t) 1]) > 0;

// ---------- nasadki (drukować wierzchem w dół) ----------
module nasadka(w, h, znak = "") {
  a = w - 2 * luz; b = h - 2 * luz; e = kolnierz_wysieg;
  union() {
    linear_extrude(plyta + wystaje) zaokr2d([a, b], max(r_otwor - luz, 0.5));
    translate([0, 0, plyta + wystaje]) linear_extrude(kolnierz) zaokr2d([a + 2 * e, b + 2 * e], 2);
    if (znak == "kropka") translate([0, 0, -0.8]) cylinder(h = 0.8, d1 = 2.4, d2 = 3.2);
    if (znak == "kreska") translate([0, 0, -0.8]) linear_extrude(0.8) square([8, 2], center = true);
    if (znak == "ramka") translate([0, 0, -0.6]) linear_extrude(0.6) difference() {
      zaokr2d([a - 3, b - 3], 1.2); zaokr2d([a - 6, b - 6], 0.8);
    }
  }
}

module przyciski() {
  translate([0, 0, 0.8]) {
    for (i = [0 : 2]) translate([i * 23, 0, 0]) nasadka(kol_w, kol_h, i == 0 ? "kropka" : i == 2 ? "kreska" : "");
    for (i = [0 : 2]) translate([i * 34, 22, 0]) nasadka(dol_w, dol_h, i == 2 ? "ramka" : "");
  }
}

// ---------- złożenie (front w stronę +Z) ----------
module czesci(lista) {
  for (c = lista) color(c[7]) translate([c[1], c[2], GL - c[3] - c[6]]) cube([c[4], c[5], c[6]]);
}

module zlozenie(bez_tylu = false) {
  color("#d9c9a8") translate([0, 0, GL]) rotate([0, 180, 0]) przod();
  if (!bez_tylu) color("#cbb994") tyl();
  color("#2a2a2a") translate([rama_c[0], rama_c[1], GL - szklo_z - 0.2]) linear_extrude(0.2) square(rama, center = true);
  color("#0b0b0d") translate([aktywny_c[0], aktywny_c[1], GL - szklo_z]) linear_extrude(0.1) square(aktywny, center = true);
  for (y = kol_y) color("#6b6f76") translate([kol_x, y, GL]) linear_extrude(wystaje) zaokr2d([kol_w - 2 * luz, kol_h - 2 * luz], r_otwor - luz);
  for (i = [0 : 2]) color(i == 2 ? "#45c08a" : "#6b6f76") translate([dol_x[i], dol_y, GL]) linear_extrude(wystaje) zaokr2d([dol_w - 2 * luz, dol_h - 2 * luz], r_otwor - luz);
  if (prototyp) color("#888888") galka_zl();
}

// części w położeniu złożenia (podgląd 3D: podglad3d/, eksport.py)
module nasadka_zl(w, h) { linear_extrude(plyta + wystaje) zaokr2d([w - 2 * luz, h - 2 * luz], r_otwor - luz); }
module ekran_zl() {
  translate([pcb_x0, pcb_y0, GL - pcb_z - ekran_pcb_t]) cube([ekran_pcb[0], ekran_pcb[1], ekran_pcb_t]);
  translate([rama_c[0], rama_c[1], GL - pcb_z]) linear_extrude(ekran_lcd_t - 0.01) square(rama, center = true);
}
// gałka: z = 0 to strona od obudowy (z wgłębieniem), z = galka_h to czoło ze znacznikiem
module galka() {
  difference() {
    union() {
      cylinder(h = galka_h - 1, d = galka_d);
      translate([0, 0, galka_h - 1]) cylinder(h = 1, d1 = galka_d, d2 = galka_d - 2);  // łagodna krawędź czoła
      for (i = [0 : 17]) rotate([0, 0, i * 20]) translate([galka_d / 2, 0, 0]) cylinder(h = galka_h - 1.5, d = 1.6, $fn = 12);
    }
    translate([0, 0, -0.1]) cylinder(h = nakretka_h + 0.1, d = nakretka_d);
    // otwór na oś w kształcie D
    translate([0, 0, nakretka_h - 0.1]) intersection() {
      cylinder(h = os_gl + 0.1, d = os_d, $fn = 40);
      translate([-os_d / 2, -os_d / 2, 0]) cube([os_plaska, os_d, os_gl + 0.1]);
    }
    // znacznik na czole (wyczuwalny palcem) - od osi do krawędzi, nad płaskim ścięciem osi
    translate([galka_d / 2 - 7, -1, galka_h - 0.8]) cube([6, 2, 1]);
  }
}
module galka_zl() { translate([W / 2 + odsuniecie, enk_c[0], GL - enk_c[1]]) rotate([0, 90, 0]) galka(); }

if (czesc == "przod") przod();
else if (czesc == "test_ekranu") test_ekranu();
else if (czesc == "przod_zl") translate([0, 0, GL]) rotate([0, 180, 0]) przod();
else if (czesc == "dzwon_zl") translate([dol_x[2], dol_y, GL - plyta]) nasadka_zl(dol_w, dol_h);
else if (czesc == "szare_zl") { for (y = kol_y) translate([kol_x, y, GL - plyta]) nasadka_zl(kol_w, kol_h); for (i = [0, 1]) translate([dol_x[i], dol_y, GL - plyta]) nasadka_zl(dol_w, dol_h); }
else if (czesc == "ekran_zl") ekran_zl();
else if (czesc == "galka_zl") galka_zl();
else if (czesc == "galka") translate([0, 0, galka_h]) rotate([180, 0, 0]) galka();  // do druku czołem w dół
else if (czesc == "tyl") tyl();
else if (czesc == "kolizja_zl") intersection() { translate([0, 0, GL]) rotate([0, 180, 0]) przod(); tyl(); }  // ma być puste
// to samo z tyłem przesuniętym o 0,5 mm w 4 strony: puste = wszędzie co najmniej 0,5 mm luzu w bok
else if (czesc == "kolizja_luz_zl") intersection() {
  translate([0, 0, GL]) rotate([0, 180, 0]) przod();
  for (d = [[0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]]) translate([d[0], d[1], 0]) tyl();
}
else if (czesc == "przyciski") przyciski();
else if (czesc == "wnetrze") { zlozenie(true); if (prototyp) czesci(komponenty); }
else zlozenie();

// ---------- kontrola ----------
function pudla(a, b, m = zapas_kolizji) = a[1] - m < b[1] + b[4] && b[1] < a[1] + a[4] + m && a[2] - m < b[2] + b[5] && b[2] < a[2] + a[5] + m && a[3] - m < b[3] + b[6] && b[3] < a[3] + a[6] + m;
// okrągła część (głośnik): koło wpisane w podstawę zamiast całego prostokąta
function okragly(c) = len(c) > 8 && c[8] == "o";
function kolo_pudlo(o, b) = let(r = o[4] / 2, cx = o[1] + r, cy = o[2] + r,
  dx = max(b[1] - cx, 0, cx - (b[1] + b[4])), dy = max(b[2] - cy, 0, cy - (b[2] + b[5]))) dx * dx + dy * dy < r * r;
function nachodzi(a, b) = pudla(a, b) && (okragly(a) ? kolo_pudlo(a, b) : okragly(b) ? kolo_pudlo(b, a) : true);
// części połączone ze sobą z natury (listwa jest przylutowana do ekranu, antena do modemu): bez zapasu
polaczone = [["Listwa ekranu (Dupont)", "Modul ekranu"], ["SIM800L", "Antena SIM800L"],
  ["ESP32-S3", "Ogranicznik ESP32"], ["ESP32-S3", "Prowadnica ESP32"], ["Koszyczek 18650", "Listwa 18650"], ["ESP32-S3", "Listwa 18650"]];
function para(a, b) = len([for (p = polaczone) if ((p[0] == a[0] && p[1] == b[0]) || (p[0] == b[0] && p[1] == a[0])) 1]) > 0;
kolizje = prototyp ? [for (i = [0 : len(komponenty) - 1]) for (j = [0 : len(wszystko) - 1])
  if (j > i && (para(komponenty[i], wszystko[j]) ? pudla(komponenty[i], wszystko[j], 0) : nachodzi(komponenty[i], wszystko[j])))
    str(komponenty[i][0], " + ", wszystko[j][0])] : [];
for (k = kolizje) echo(str("UWAGA: kolizja ", k));
poza = prototyp ? [for (c = komponenty) if (c[1] < -W / 2 + sciana - 0.01 || c[1] + c[4] > W / 2 - sciana + 0.01 || c[2] < -H / 2 + sciana - 0.01 || c[2] + c[5] > H / 2 - sciana + 0.01 || c[3] < plyta || c[3] + c[6] > z_dno + 0.01) c[0]] : [];
for (p = poza) echo(str("UWAGA: poza wnetrzem ", p));
// elementy frontu i tyłu nie mogą wystawać przez ściany (np. słupki paska przy węższej obudowie)
for (c = struktury) if (!(c[0] == "Slupek wkretu") && (c[1] < -W / 2 + sciana - 0.01 || c[1] + c[4] > W / 2 - sciana + 0.01 || c[2] < -H / 2 + sciana - 0.01 || c[2] + c[5] > H / 2 - sciana + 0.01)) echo(str("UWAGA: przez sciane ", c[0]));
if (kol_x - kol_w / 2 - kolnierz_wysieg < pcb_x0 + ekran_pcb[0] + 0.2) echo("UWAGA: kolumna przyciskow nad plytka ekranu");
if (dol_y + dol_h / 2 + kolnierz_wysieg > pcb_y0 - 0.2) echo("UWAGA: dolny rzad pod plytka ekranu");
// między dolnym przyciskiem kolumny a Dzwoń taki sam odstęp jak między pozostałymi (żeby nie
// nacisnąć dwóch naraz); kolumna i dolny rząd zachodzą na siebie w poziomie
if (kol_y[2] - kol_h / 2 < dol_y + dol_h / 2 + przerwa - 0.01) echo("UWAGA: kolumna nachodzi na dolny rzad (odstep przyciskow < przerwa)");
if (okno_c[0] - okno[0] / 2 < pcb_x0 - 0.2 || okno_c[0] + okno[0] / 2 > pcb_x0 + ekran_pcb[0] + 0.2) echo("UWAGA: ramka ekranu wychodzi poza plytke w poziomie");
if (okno_c[1] - okno[1] / 2 < pcb_y0 - 0.2 || okno_c[1] + okno[1] / 2 > pcb_y0 + ekran_pcb[1] + 0.2) echo("UWAGA: ramka ekranu wychodzi poza plytke w pionie");
for (o = otwory) if (o[2] - o[4] / 2 < przod_h + 0.8 && o[2] + o[4] / 2 > przod_h - 0.8) echo(str("UWAGA: otwor na laczeniu frontu z tylem: ", o));
// dane dla tools/uklad.py (rysunek wnętrza z opisami)
if (prototyp) for (c = wszystko) echo(str("UKLAD;", c[0], ";", c[1], ";", c[2], ";", c[3], ";", c[4], ";", c[5], ";", c[6], ";", c[7]));
echo(str("UKLAD_OBUDOWA;", W, ";", H, ";", GL, ";", pcb_x0, ";", pcb_y0, ";", okno_c[0], ";", okno_c[1], ";", okno[0], ";", okno[1]));
for (o = otwory) echo(str("UKLAD_OTWOR;", o[0], ";", o[1], ";", o[2], ";", o[3], ";", o[4]));
dociski_ekranu = len([for (cx = [0, 1], cy = [0, 1]) if (!w_komponencie([pcb_x0 + 3 + cx * (ekran_pcb[0] - 6), pcb_y0 + 3 + cy * (ekran_pcb[1] - 6)])) 1]);
if (len(ekran_otwory) == 0 && dociski_ekranu < 2) echo(str("INFO: dociskow ekranu z tylu: ", dociski_ekranu, " (miejsce zajete przez moduly) - plytke ekranu przyklej do podkladek klejem na goraco"));
echo(str("Zeano v3 (", wariant, "): ", W, " x ", H, " x ", GL, " mm"));
