"""Rejestracja Zeano na serwerze przy składaniu (przed wydaniem urządzenia).

Serwer z ZEANO_REQUIRE_PROVISIONED=1 przyjmuje tylko urządzenia, których id i skrót sekretu zna
z góry. Bez tego ktoś mógłby zająć id (6 znaków z adresu MAC), zanim prawdziwe Zeano pierwszy raz
się połączy, i zablokować je na zawsze.

  SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... python3 tools/register_device.py [--port /dev/ttyACM0]

Skrypt wysyła "ident" do konsoli USB, odczytuje id i sekret i zapisuje w tabeli devices id oraz
SHA-256 sekretu (samego sekretu serwer nie przechowuje). Ponowne uruchomienie dla tego samego
urządzenia nic nie psuje. Bez urządzenia: --line "ident ZEANO-... <sekret>" (skopiowane z konsoli).
--dry-run wypisuje polecenie SQL zamiast wysyłać.

Pomoc techniczna: gdy pamięć Zeano została całkowicie wyczyszczona (wgrywanie z kasowaniem flash),
urządzenie ma nowy sekret i ekran "Serwer nie rozpoznaje tego Zeano". --replace podmienia skrót
sekretu na serwerze po wpisaniu numeru urządzenia - dane rodziny zostają.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

IDENT = re.compile(r"^ident (ZEANO-[0-9A-F]{6}) ([0-9a-f]{64})$")


def parse(line: str):
    m = IDENT.match(line.strip())
    return (m.group(1), m.group(2)) if m else None


def read_serial(port: str | None, timeout=8.0):
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        sys.exit("brak pyserial: pip install pyserial (albo użyj Pythona z PlatformIO)")
    if not port:
        ports = [p.device for p in list_ports.comports() if "USB" in (p.description or "") or "ACM" in p.device]
        if len(ports) != 1:
            sys.exit(f"podaj --port (znalezione: {ports or 'żadne'})")
        port = ports[0]
    with serial.Serial(port, 115200, timeout=0.5) as s:
        time.sleep(0.3)
        s.reset_input_buffer()
        s.write(b"ident\n")
        end = time.time() + timeout
        while time.time() < end:
            got = parse(s.readline().decode("utf-8", "replace"))
            if got:
                return got
    sys.exit(f"{port}: brak odpowiedzi na 'ident' - czy to Zeano z aktualnym oprogramowaniem?")


def rest(method, url, key, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method)
    req.add_header("apikey", key)
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("Content-Type", "application/json")
    req.add_header("Prefer", "return=minimal")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read() or b"null")


def register(dev_id: str, secret: str, replace=False):
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        sys.exit("ustaw SUPABASE_URL i SUPABASE_SERVICE_ROLE_KEY (albo --dry-run)")
    h = hashlib.sha256(secret.encode()).hexdigest()
    base = url.rstrip("/") + "/rest/v1/devices"
    rows = rest("GET", f"{base}?select=secret_hash&id=eq.{urllib.parse.quote(dev_id)}", key)
    if rows:
        if rows[0]["secret_hash"] == h:
            print(f"{dev_id}: już zarejestrowane")
            return
        # inny sekret pod tym id: ktoś je zajął albo pamięć urządzenia została wyczyszczona
        if not replace:
            sys.exit(f"{dev_id}: serwer zna to id z INNYM sekretem - sprawdź, zanim cokolwiek nadpiszesz (--replace)")
        if input(f"Podmienić klucz {dev_id}? Urządzenie musi być fizycznie u Ciebie. Wpisz numer: ").strip() != dev_id:
            sys.exit("przerwane")
        rest("PATCH", f"{base}?id=eq.{urllib.parse.quote(dev_id)}", key, {"secret_hash": h})
        print(f"{dev_id}: klucz podmieniony")
        return
    rest("POST", base, key, {"id": dev_id, "secret_hash": h})
    print(f"{dev_id}: zarejestrowane")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", help="port szeregowy, np. /dev/ttyACM0 albo COM5")
    ap.add_argument("--line", help='odpowiedź na "ident" skopiowana z konsoli, zamiast czytać z USB')
    ap.add_argument("--dry-run", action="store_true", help="wypisz SQL zamiast wysyłać")
    ap.add_argument("--replace", action="store_true", help="podmień inny klucz pod tym id (pomoc techniczna)")
    a = ap.parse_args()
    got = parse(a.line) if a.line else read_serial(a.port)
    if not got:
        sys.exit('niepoprawna linia - oczekiwane: ident ZEANO-XXXXXX <64 znaki hex>')
    dev_id, secret = got
    if a.dry_run:
        h = hashlib.sha256(secret.encode()).hexdigest()
        print(f"insert into devices (id, secret_hash) values ('{dev_id}', '{h}') on conflict (id) do nothing;")
    else:
        register(dev_id, secret, a.replace)


if __name__ == "__main__":
    main()
