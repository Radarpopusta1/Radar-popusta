# Radar Popusta — Arhitektura Sistema (24/7)

## 1. Aktivnih 12 Telegram Soba (Chat ID: `-1005933881365`)
- **#2**: Patike / sportska oprema (obavezna slika)
- **#3**: Parfemi / drogerija (obavezna slika)
- **#4**: Bebe / deca (obavezna slika)
- **#5**: Hrana / marketi (iz `marketi_katalog.json.gz`, bez slike — lanac + akcija vs medijana lanaca)
- **#6**: Tehnika (obavezna slika)
- **#7**: Igračke / gejming (obavezna slika)
- **#8**: Putovanja / avio karte / turističke agencije (bez obavezne slike, bez precrtane cene; Aviasales isključen)
- **#9**: Odeća / moda (obavezna slika)
- **#250**: Kuća / Dekor (obavezna slika)
- **#271**: Autodelovi / gume (bez obavezne slike, prag bez precrtane cene)
- **#274**: Apoteke / Zdravlje (obavezna slika)
- **#1188**: Alati / bašta (obavezna slika)
- **General**: Zaključan za spam (samo uvodna poruka dobrodošlice)

## 2. Izvori Podataka (367.238 Proizvoda) i Raspored
- **GitHub Actions (`.github/workflows/main.yml`)**: `17 6,8,10,12,14,16,18,20 * * *` UTC (`07:17–21:17 CET` na svaka 2h; tihi noćni režim `22:00–06:00 CET`).
- **Web prodavnice (`prodavnice_cene.json`)**: ~5.392 artikla sa `curl_cffi [8x]` + `Chrome [2-tab]`; pamti poslednjih 30 dnevnih cena u polju `"ist"` za 30-dnevnu medijanu.
- **Affiliate XML feedovi (`marketi_i_apoteke.py` + `feed_urlovi.txt`)**: ~261.410 artikala (`Shoppster`, `GymBeam`, `Tirendo`, `Autogume`).
- **Supermarketi 12 lanaca (`osvezi_markete.py` -> `marketi_katalog.json.gz`)**: ~100.436 artikala sa `data.gov.rs` (osvežava Termux cron u `07:35h`), napaja `/korpa`, `/prati` i Sobu `#5`.

## 3. Zaštite, Rezerva i Monetizacija
- **7-dnevna zaštita od duplikata**: `poslati_linkovi.json` (čuva se u git-u između krugova).
- **12-časovna rezerva po sobi**: `rezerva_12h.json` (čuva višak dobrih ponuda preko satnog limita `2/h` i dopunjava prazne sobe).
- **Naučno bodovanje i pragovi**: `soba_klasifikator.py` (`_mapiraj_12_soba`, `je_validan_naziv_za_objavu`) + `radar.py` (`_naucni_skor_artikla`, `Limit brenda 1/4h`).
- **Affiliate redirecter (`api/go.py` na Vercel-u)**: Automatski dodaje `a_aid=radarpopusta&utm_source=dognet&utm_medium=affiliate` za Shoppster, GymBeam, Tirendo, Autogume i broji klikove u `klikovi_statistika.json`.
