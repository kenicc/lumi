#pragma once
// Ustawienia wariantu, gdy projekt buduje Arduino IDE. PlatformIO podaje je w platformio.ini
// (build_flags), a Arduino IDE nie ma takiej możliwości - dlatego są tutaj.
// Inny wariant w Arduino IDE: zmień poniższe linie (np. ZEANO_DEVKIT_V10 dla płytki v1.0).
#if defined(ARDUINO) && !defined(PLATFORMIO)
#ifndef ZEANO_VARIANT
#define ZEANO_VARIANT "allegro"
#define ZEANO_PANEL_ST7789
#define ZEANO_PANEL_INVERT 0
#define ZEANO_MODEM_RESET_ONLY
#define ZEANO_WEB_PANEL  // przyciski w przeglądarce: http://<adres>:8080 (tylko prototyp)
#define ZEANO_AUDIO_MODEM  // dźwięk z głośnika modemu (prototyp bez DAC i radia FM)
#define ZEANO_DEVKIT_V10  // dioda RGB na GPIO48 (YD-ESP32-S3, DevKitC v1.0); przy v1.1 usuń tę linię
#endif
#endif
