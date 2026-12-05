-- Zeano - schemat bazy (Supabase / Postgres). Uruchom w SQL Editor nowego projektu.
--
-- Zasada bezpieczeństwa: RLS włączone, a zasad (policies) brak. Przeglądarka nie czyta ani nie
-- zapisuje tabel bezpośrednio - wszystko idzie przez serwer aplikacji (klucz serwisowy), który
-- sprawdza rolę użytkownika przy każdym zapytaniu (src/lib/access.ts).

create table if not exists profiles (
  user_id uuid primary key references auth.users on delete cascade,
  display_name text not null check (char_length(display_name) between 1 and 24),
  -- forma czasownika w komunikacie na urządzeniu: f "Ania dodała", m "Marek dodał", n "Ania dodaje"
  form text not null default 'n' check (form in ('f', 'm', 'n')),
  created_at timestamptz not null default now()
);

create table if not exists devices (
  id text primary key check (id ~ '^ZEANO-[0-9A-F]{6}$'),
  secret_hash text not null,          -- sha256 sekretu urządzenia
  pair_hash text,                     -- sha256 kodu parowania z ekranu Zeano
  name text,                          -- "Mama", "Dziadek Józef"
  settings jsonb,                     -- ustawienia edytowane w aplikacji (src/lib/schema.ts)
  config jsonb,                       -- dokument wysyłany do urządzenia
  config_version int not null default 0,
  applied_version int not null default 0,  -- wersja potwierdzona przez urządzenie
  status jsonb,                       -- bateria, zasięg, wersja oprogramowania
  variant text,
  fw text,
  last_seen timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists members (
  device_id text not null references devices on delete cascade,
  user_id uuid not null references auth.users on delete cascade,
  role text not null check (role in ('guardian', 'family', 'friend')),
  created_at timestamptz not null default now(),
  primary key (device_id, user_id)
);
-- zmiana nazwy LUMI -> Zeano: istniejąca baza dostaje nową regułę id (stare wiersze zostają,
-- "not valid" nie sprawdza ich wstecz; nowe urządzenia muszą mieć id ZEANO-XXXXXX)
alter table devices drop constraint if exists devices_id_check;
alter table devices add constraint devices_id_check check (id ~ '^ZEANO-[0-9A-F]{6}$') not valid;

create index if not exists members_user on members (user_id);

create table if not exists invites (
  id uuid primary key default gen_random_uuid(),
  device_id text not null references devices on delete cascade,
  email text not null,
  role text not null check (role in ('family', 'friend')),
  created_by uuid references auth.users on delete set null,
  created_at timestamptz not null default now(),
  unique (device_id, email)
);
create index if not exists invites_email on invites (lower(email));

create table if not exists changes (
  id bigserial primary key,
  device_id text not null references devices on delete cascade,
  user_id uuid references auth.users on delete set null,
  author text not null,
  summary text not null,
  version int not null,
  created_at timestamptz not null default now()
);
create index if not exists changes_device on changes (device_id, created_at desc);

alter table profiles enable row level security;
alter table devices enable row level security;
alter table members enable row level security;
alter table invites enable row level security;
alter table changes enable row level security;

-- Zmiany schematu po pierwszej wersji (bezpieczne do ponownego uruchomienia)
alter table devices add column if not exists fw_build int not null default 0;
alter table devices add column if not exists offline_alerted boolean not null default false;
-- ustawienia zrobione na samym Zeano przed parowaniem (kontakty, tekst, dzwonek) - parowanie zaczyna od nich
alter table devices add column if not exists local_settings jsonb;

-- Wiadomości od rodziny (krótki tekst na ekranie Zeano, z potwierdzeniem przeczytania)
create table if not exists messages (
  id bigserial primary key,
  device_id text not null references devices on delete cascade,
  user_id uuid references auth.users on delete set null,
  author text not null,
  text text not null check (char_length(text) between 1 and 120),
  created_at timestamptz not null default now(),
  read_at timestamptz
);
create index if not exists messages_device on messages (device_id, id desc);
alter table messages enable row level security;

-- Propozycje kontaktów od znajomych (znajomi nie widzą listy kontaktów, opiekun/rodzina akceptuje)
create table if not exists contact_proposals (
  id bigserial primary key,
  device_id text not null references devices on delete cascade,
  user_id uuid references auth.users on delete set null,
  author text not null,
  name text not null check (char_length(name) between 1 and 24),
  number text not null,
  status text not null default 'pending' check (status in ('pending', 'accepted', 'rejected')),
  created_at timestamptz not null default now()
);
create index if not exists contact_proposals_device on contact_proposals (device_id, status);
alter table contact_proposals enable row level security;

-- Powiadomienia push (Web Push) - jedna subskrypcja na przeglądarkę/telefon
create table if not exists push_subscriptions (
  endpoint text primary key,
  user_id uuid not null references auth.users on delete cascade,
  p256dh text not null,
  auth text not null,
  created_at timestamptz not null default now()
);
create index if not exists push_user on push_subscriptions (user_id);
alter table push_subscriptions enable row level security;

-- Przypomnienia: co Zeano zgłosiło (potwierdzone, odłożone, bez potwierdzenia)
create table if not exists reminder_events (
  id bigserial primary key,
  device_id text not null references devices on delete cascade,
  reminder_id text not null,
  text text not null,
  minute int not null,
  status text not null check (status in ('done', 'snoozed', 'missed', 'shown')),
  at timestamptz not null default now()
);
create index if not exists reminder_events_device on reminder_events (device_id, at desc);
alter table reminder_events enable row level security;
-- 'nodata': Zeano nie dało znać o przypomnieniu (wyłączone?) - serwer zawiadomił rodzinę, raz
alter table reminder_events drop constraint if exists reminder_events_status_check;
alter table reminder_events add constraint reminder_events_status_check
  check (status in ('done', 'snoozed', 'missed', 'shown', 'nodata'));

-- Wydania oprogramowania (dodaje je firmware/tools/release.py kluczem serwisowym)
create table if not exists firmware_releases (
  id bigserial primary key,
  variant text not null,          -- środowisko PlatformIO: allegro, proto, series
  build int not null,
  version text not null,
  url text not null,
  size int not null,
  sha256 text not null check (sha256 ~ '^[0-9a-f]{64}$'),
  signature text not null,        -- ECDSA P-256 (DER, base64) nad SHA-256 obrazu
  notes text not null default '',
  active boolean not null default true,  -- false = wstrzymaj wydanie
  created_at timestamptz not null default now(),
  unique (variant, build)
);
alter table firmware_releases enable row level security;

insert into storage.buckets (id, name, public, file_size_limit)
values ('firmware', 'firmware', true, 6291456)
on conflict (id) do nothing;

-- Zdjęcia kontaktów: PRYWATNY kosz. Zeano pobiera je przez /api/device/photo (z sekretem urządzenia),
-- aplikacja pokazuje je tylko członkom rodziny (/d/<id>/foto/<skrót>).
insert into storage.buckets (id, name, public, file_size_limit)
values ('photos', 'photos', false, 1048576)
on conflict (id) do nothing;

-- Muzyka od rodziny: publiczny kosz z losowymi nazwami plików (urządzenie pobiera MP3 bez logowania).
-- Wgrywanie tylko przez podpisany adres wydawany przez serwer po sprawdzeniu roli.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('music', 'music', true, 20971520, array['audio/mpeg'])
on conflict (id) do nothing;
