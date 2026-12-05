#include "../BuildConfig.h"
#include "SelfTest.h"

#include <Arduino.h>

#include <string>

#include "../audio/AudioOut.h"
#include "../hw/Battery.h"
#include "../hw/Board.h"
#include "../modem/Modem.h"
#include "../net/Net.h"
#include "../ui/Icons.h"
#include "../ui/Ui.h"

LV_FONT_DECLARE(zeano_b20);
LV_FONT_DECLARE(zeano_r20);
LV_FONT_DECLARE(zeano_b28);

namespace selftest {

namespace {

enum class Step : uint8_t { Screen, Buttons, Wheel, Modem, Sound, Battery, Network, Summary };
enum class Res : uint8_t { None, Pass, Fail };

constexpr int STEPS = 7;  // bez podsumowania
const char* const kStepName[STEPS] = {"Ekran", "Przyciski", "Rolka", "Modem", "Dźwięk", "Bateria", "Sieć"};

struct Btn {
  Key key;
  const char* name;
  int gpio;
};
const Btn kButtons[] = {{Key::Top, "Górny", pins::BTN_TOP},       {Key::Mid, "Środkowy", pins::BTN_MID},
                        {Key::Bottom, "Dolny", pins::BTN_BOTTOM}, {Key::Music, "Muzyka", pins::BTN_MUSIC},
                        {Key::Home, "Home", pins::BTN_HOME},      {Key::Call, "Dzwoń", pins::BTN_CALL},
                        {Key::Power, "Włącznik", pins::BTN_POWER}};
constexpr int NBTN = sizeof(kButtons) / sizeof(kButtons[0]);

bool on = false;
Step step = Step::Screen;
Res results[STEPS];
std::string notes[STEPS];
uint32_t stepAt = 0, lastDraw = 0, lastBeep = 0;
bool pressed[NBTN];
int wheelRight = 0, wheelLeft = 0;
bool wheelPhaseLeft = false;
lv_obj_t* liveLbl = nullptr;

uint32_t elapsed() { return millis() - stepAt; }

// Układ jak na pozostałych ekranach: kafelek z tytułem i podpowiedzią, pod nim kafelek z treścią.
lv_obj_t* tiles() {
  lv_obj_t* col = ui::column(ui::content(), ui::TILE_GAP);
  lv_obj_set_size(col, lv_pct(100), lv_pct(100));
  return col;
}

void header(lv_obj_t* col, const char* title, const char* hint) {
  auto& P = ui::pal();
  lv_obj_t* t = ui::tile(col);
  lv_obj_set_width(t, lv_pct(100));
  char b[64];
  snprintf(b, sizeof b, "Test %d z %d: %s", (int)step + 1, STEPS, title);
  ui::label(t, &zeano_b20, P.accent, b, true);
  if (hint) ui::label(t, &zeano_r20, P.text, hint, true);
}

lv_obj_t* body(lv_obj_t* col) {
  lv_obj_t* t = ui::tile(col);
  lv_obj_set_width(t, lv_pct(100));
  lv_obj_set_flex_grow(t, 1);
  lv_obj_set_flex_align(t, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_START, LV_FLEX_ALIGN_START);
  return t;
}

// wartość na żywo (rolka, modem, bateria, sieć) w kafelku pod tytułem
void live(lv_obj_t* col, const lv_font_t* f) {
  liveLbl = ui::label(body(col), f, ui::pal().text, "", true);
}

void draw() {
  auto& P = ui::pal();
  ui::clearContent();
  ui::setContentWide(true);
  ui::hideRails();
  liveLbl = nullptr;
  lastDraw = millis();
  lv_obj_t* col = tiles();
  switch (step) {
    case Step::Screen: {
      // pasy kolorów: od razu widać negatyw albo zamieniony czerwony z niebieskim
      const uint32_t cols[] = {0xFF0000, 0x00FF00, 0x0000FF, 0xFFFFFF};
      lv_obj_t* bars = ui::row(col, ui::TILE_GAP);
      lv_obj_set_size(bars, lv_pct(100), 96);
      for (int i = 0; i < 4; i++) {
        lv_obj_t* r = lv_obj_create(bars);
        lv_obj_remove_style_all(r);
        lv_obj_set_style_bg_opa(r, LV_OPA_COVER, 0);
        lv_obj_set_style_bg_color(r, lv_color_hex(cols[i]), 0);
        lv_obj_set_style_radius(r, 14, 0);
        lv_obj_set_height(r, lv_pct(100));
        lv_obj_set_flex_grow(r, 1);
      }
      lv_obj_t* t = body(col);
      ui::label(t, &zeano_b20, P.text, "Kolejno: czerwony, zielony, niebieski, biały?", true);
      ui::label(t, &zeano_r20, P.dim, "Górny = tak, dolny = nie", true);
      break;
    }
    case Step::Buttons: {
      header(col, "przyciski", "Naciśnij każdy po kolei.");
      // każdy przycisk to kafelek: po naciśnięciu zielony (numer GPIO dla składającego)
      lv_obj_t* grid = ui::row(col, ui::TILE_GAP);
      lv_obj_set_width(grid, lv_pct(100));
      lv_obj_set_flex_grow(grid, 1);
      lv_obj_set_flex_flow(grid, LV_FLEX_FLOW_ROW_WRAP);
      lv_obj_set_style_pad_row(grid, ui::TILE_GAP, 0);
      for (int i = 0; i < NBTN; i++) {
        lv_obj_t* c = ui::tile(grid);
        lv_obj_set_size(c, (320 - 16 - ui::TILE_GAP) / 2, LV_SIZE_CONTENT);
        lv_obj_set_style_pad_ver(c, 3, 0);
        if (pressed[i]) lv_obj_set_style_bg_color(c, P.highContrast ? P.bg : lv_color_mix(P.yes, P.bg, 80), 0);
        char b[40];
        snprintf(b, sizeof b, "%s %s %d", pressed[i] ? IC_CHECK : "", kButtons[i].name, kButtons[i].gpio);
        ui::label(c, &zeano_b20, pressed[i] ? P.yes : P.text, b);
      }
      break;
    }
    case Step::Wheel:
      header(col, "rolka głośności", wheelPhaseLeft ? "Teraz pokręć w LEWO (ciszej)." : "Pokręć w PRAWO (głośniej).");
      live(col, &zeano_b28);
      break;
    case Step::Modem:
      header(col, "modem i karta SIM", "Czekam na modem i sieć (do 2 minut). Górny = pomiń.");
      live(col, &zeano_r20);
      break;
    case Step::Sound: {
      header(col, "dźwięk", nullptr);
      lv_obj_t* t = body(col);
      ui::label(t, &zeano_b28, P.text, "Słyszysz sygnał co kilka sekund?", true);
      ui::label(t, &zeano_r20, P.dim, "Górny = tak, dolny = nie", true);
      break;
    }
    case Step::Battery:
      header(col, "bateria", "Górny = dalej");
      live(col, &zeano_b28);
      break;
    case Step::Network:
      header(col, "Wi-Fi i serwer", "Informacyjnie - zależy od konfiguracji. Górny = dalej");
      live(col, &zeano_r20);
      break;
    case Step::Summary: {
      int bad = 0;
      for (int i = 0; i < STEPS; i++) bad += results[i] != Res::Pass;
      lv_obj_t* h = ui::tile(col);
      lv_obj_set_width(h, lv_pct(100));
      if (!P.highContrast) lv_obj_set_style_bg_color(h, lv_color_mix(bad ? P.no : P.yes, P.bg, 52), 0);
      char hb[48];
      if (bad) snprintf(hb, sizeof hb, "Wynik: %d do poprawy", bad);
      else strlcpy(hb, "Wynik: wszystko działa", sizeof hb);
      ui::label(h, &zeano_b20, bad ? P.no : P.yes, hb);
      lv_obj_t* t = body(col);
      lv_obj_set_style_pad_row(t, 0, 0);
      for (int i = 0; i < STEPS; i++) {
        char b[96];
        bool ok = results[i] == Res::Pass;
        // na ekranie krótka przyczyna, pełna podpowiedź (które piny sprawdzić) jest w konsoli USB
        std::string shortNote = notes[i].substr(0, notes[i].find(':'));
        snprintf(b, sizeof b, "%s %s%s%s", ok ? IC_CHECK : IC_CLOSE, kStepName[i], shortNote.empty() ? "" : ": ",
                 shortNote.c_str());
        ui::label(t, &zeano_b20, ok ? P.yes : P.no, b, true);  // ta czcionka ma ikony
      }
      break;
    }
  }
}

void finish(Res r, const std::string& note = "") {
  int i = (int)step;
  results[i] = r;
  notes[i] = note;
  Serial.printf("[test] %s: %s%s%s\n", kStepName[i], r == Res::Pass ? "OK" : "BLAD", note.empty() ? "" : " - ",
                note.c_str());
  step = (Step)(i + 1);
  stepAt = millis();
  if (step == Step::Summary) {
    int bad = 0;
    for (auto x : results) bad += x != Res::Pass;
    Serial.printf("[test] koniec: %d z %d w porzadku\n", STEPS - bad, STEPS);
  }
  draw();
}

void updateLive() {
  if (!liveLbl) return;
  char b[160];
  switch (step) {
    case Step::Wheel:
      snprintf(b, sizeof b, "w prawo: %d   w lewo: %d", wheelRight, wheelLeft);
      break;
    case Step::Modem: {
      modem::Status m = modem::status();
      snprintf(b, sizeof b, "modem: %s %s\nSIM: %s, sieć: %s, zasięg %d/4\nczekam %u s", m.ready ? modem::vendorName(m.vendor) : "brak odpowiedzi",
               m.model, m.ready ? (m.simOk ? "jest" : "BRAK") : "-", m.registered ? "jest" : "szukam", m.bars,
               (unsigned)(elapsed() / 1000));
      break;
    }
    case Step::Battery:
      snprintf(b, sizeof b, "%u mV, %u%%%s", battery::millivolts(), battery::percent(), battery::charging() ? ", ładuje" : "");
      break;
    case Step::Network:
      snprintf(b, sizeof b, "%s\n%s", net::wifiConnected() ? ("Wi-Fi: " + net::wifiSsid()).c_str() : "Wi-Fi: brak",
               net::cloudName(net::cloud()));
      break;
    default: return;
  }
  lv_label_set_text(liveLbl, b);
}

std::string missingButtons() {
  std::string s;
  for (int i = 0; i < NBTN; i++)
    if (!pressed[i]) s += (s.empty() ? "" : ", ") + std::string(kButtons[i].name) + " GPIO" + std::to_string(kButtons[i].gpio);
  return s;
}

}  // namespace

void start() {
  on = true;
  step = Step::Screen;
  for (int i = 0; i < STEPS; i++) {
    results[i] = Res::None;
    notes[i].clear();
  }
  for (bool& p : pressed) p = false;
  wheelRight = wheelLeft = 0;
  wheelPhaseLeft = false;
  stepAt = millis();
  Serial.println("[test] start testu sprzetu");
  draw();
}

void stop() {
  on = false;
  ui::setContentWide(false);
}

bool active() { return on; }

void onKey(Key k, Ev type) {
  bool yes = k == Key::Top && type == Ev::KeyShort;
  bool no = k == Key::Bottom && type == Ev::KeyShort;
  switch (step) {
    case Step::Screen:
      if (yes) finish(Res::Pass);
      if (no)
        finish(Res::Fail, "złe kolory: negatyw - przełącz ZEANO_PANEL_INVERT; czerwony z niebieskim zamienione - rgb_order w Display.cpp");
      break;
    case Step::Buttons:
      for (int i = 0; i < NBTN; i++)
        if (kButtons[i].key == k && !pressed[i]) {
          pressed[i] = true;
          audio::sound(audio::Sound::Key);
          draw();
        }
      {
        bool all = true;
        for (bool p : pressed) all &= p;
        if (all) finish(Res::Pass);
      }
      break;
    case Step::Wheel:
    case Step::Modem:
    case Step::Battery:
    case Step::Network:
      if (yes) {
        if (step == Step::Battery) {
          uint16_t mv = battery::millivolts();
          finish(mv > 3000 && mv < 4400 ? Res::Pass : Res::Fail,
                 mv > 3000 && mv < 4400 ? "" : "napięcie poza zakresem: dzielnik na GPIO1 albo AT+CBC z SIM800L");
        } else if (step == Step::Network) {
          net::Cloud c = net::cloud();
          finish(c == net::Cloud::Ok || c == net::Cloud::Unclaimed ? Res::Pass : Res::Fail, net::cloudName(c));
        } else {
          finish(Res::Fail, "pominięty");
        }
      }
      break;
    case Step::Sound:
      if (yes) finish(Res::Pass);
      if (no) finish(Res::Fail, "głośnik: SPK+/SPK- modemu (Allegro) albo PAM8302 i GPIO14");
      break;
    case Step::Summary:
      if (type == Ev::KeyShort) stop();
      break;
  }
}

void onWheel(int steps) {
  if (step != Step::Wheel) return;
  if (steps > 0) wheelRight += steps;
  else wheelLeft -= steps;
  if (!wheelPhaseLeft && wheelRight >= 3) {
    wheelPhaseLeft = true;
    draw();
  } else if (!wheelPhaseLeft && wheelLeft >= 3) {
    finish(Res::Fail, "kierunek odwrócony: zamień CLK i DT (GPIO40/41)");
    return;
  } else if (wheelPhaseLeft && wheelLeft >= 3) {
    finish(Res::Pass);
    return;
  }
  updateLive();
}

void tick() {
  if (!on) return;
  uint32_t now = millis();
  if (now - lastDraw > 500) {
    lastDraw = now;
    updateLive();
  }
  switch (step) {
    case Step::Buttons:
      if (elapsed() > 60000) finish(Res::Fail, "brak reakcji: " + missingButtons() + " (druga nóżka do GND)");
      break;
    case Step::Wheel:
      if (elapsed() > 30000) finish(Res::Fail, "brak impulsów: CLK GPIO40, DT GPIO41, zasilanie modułu 3V3");
      break;
    case Step::Modem: {
      modem::Status m = modem::status();
      if (m.ready && m.simOk && m.registered) {
        finish(Res::Pass, std::string(modem::vendorName(m.vendor)) + (m.op[0] ? ", " : "") + m.op);
      } else if (elapsed() > 120000) {
        if (!m.ready) finish(Res::Fail, "nie odpowiada: TX GPIO47 przez dzielnik do RXD, RXD modemu do GPIO48 (v1.0: 38), wspólna masa, 3,7-4,2 V");
        else if (!m.simOk) finish(Res::Fail, "brak karty SIM albo włączony PIN");
        else finish(Res::Fail, "brak sieci: antena, zasięg 2G (SIM800L) lub VoLTE u operatora");
      }
      break;
    }
    case Step::Sound:
      if (now - lastBeep > 3000) {
        lastBeep = now;
        audio::sound(audio::Sound::Confirm);
      }
      break;
    default: break;
  }
}

}  // namespace selftest
