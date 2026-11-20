  import gzip, json, os, re, time, urllib.parse, urllib.request

TOKEN = "9257508899:AAG5_jnKOzXCOjwX3Vbkk9dCEz0-pJjuSng"
CHAT_ID = "-1004373125385"
BAZA_FAJL = "prodavnice_cene.json"
MIN_POPUST = 20

SPORTSKE_PRODAVNICE = [
    ("Buzz", "www.buzzsneakers.rs", "/patike"),
    ("Sport Vision", "www.sportvision.rs", "/patike"),
    ("Sport Vision", "www.sportvision.rs", "/odeca"),
]

JASMIN_KATEGORIJE = [
    "/parfemi.html",
    "/sminka.html",
]


def posalji_telegram(tekst):
  domen = "api.telegram.org"
  url = "https://" + domen + "/bot" + TOKEN + "/sendMessage"
  podaci = urllib.parse.urlencode(
      {"chat_id": CHAT_ID, "text": tekst, "parse_mode": "HTML"}
  ).encode("utf-8")
  zahtev = urllib.request.Request(url, data=podaci)
  try:
    with urllib.request.urlopen(zahtev, timeout=15) as odgovor:
      return json.loads(odgovor.read().decode("utf-8"))
  except Exception as e:
    print("Greska pri slanju na Telegram:", e)


def skini_stranicu(url):
  zaglavlje = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " Chrome/130.0.0.0 Safari/537.36"
      ),
      "Accept-Encoding": "gzip",
  }
  zahtev = urllib.request.Request(url, headers=zaglavlje)
  with urllib.request.urlopen(zahtev, timeout=20) as odgovor:
    podaci = odgovor.read()
    if odgovor.info().get("Content-Encoding") == "gzip":
      podaci = gzip.decompress(podaci)
    return podaci.decode("utf-8", errors="ignore")


def skeniraj_sportsku_opremu(svi_artikli):
  for ime_radnje, domen, kategorija in SPORTSKE_PRODAVNICE:
    print(f"Skeniram {ime_radnje} ({kategorija})...")
    for strana in range(1, 5):
      url = "https://" + domen + kategorija + (
          "" if strana == 1 else "/page-" + str(strana - 1)
      )
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid na strani {strana}: {e}")
        break

      kartice = html.split('class="item-data')
      novih = 0
      for kartica in kartice[1:]:
        link_m = re.search(r'<a[^>]+href="([^"]+)"[^>]+title="([^"]+)"', kartica)
        cena_m = re.search(
            r'class="current-price[^"]*".*?<span class="value">([\d\.,]+)</span>',
            kartica,
            re.S,
        )
        if link_m and cena_m:
          link = link_m.group(1).strip()
          if not link.startswith("http"):
            link = "https://" + domen + link
          naziv = link_m.group(2).strip()
          cena_tekst = cena_m.group(1).replace(".", "").replace(",", ".")
          try:
            cena = float(cena_tekst)
            if link not in svi_artikli:
              svi_artikli[link] = {
                  "radnja": ime_radnje,
                  "naziv": naziv,
                  "cena": cena,
              }
              novih += 1
          except:
            pass
      if novih == 0:
        break
      time.sleep(1.0)


def skeniraj_jasmin(svi_artikli):
  domen = "www.jasmin.rs"
  for kat in JASMIN_KATEGORIJE:
    print(f"Skeniram Jasmin ({kat})...")
    for strana in range(1, 5):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid na strani {strana}: {e}")
        break

      stavke = re.findall(
          r'\{"item_name":"([^"]+)","item_id":"([^"]+)","currency":"RSD","item_category":"[^"]*","price":([\d\.]+)',
          html,
      )
      novih = 0
      for naziv, item_id, cena_str in stavke:
        cist_naziv = naziv.encode("utf-8").decode(
            "unicode_escape", errors="ignore"
        )
        kljuc = "https://" + domen + "/catalogsearch/result/?q=" + item_id
        if kljuc not in svi_artikli:
          svi_artikli[kljuc] = {
              "radnja": "Jasmin",
              "naziv": cist_naziv,
              "cena": float(cena_str),
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(1.0)


def pokreni_radar():
  stara_baza = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      stara_baza = json.load(f)

  novi_podaci = {}
  skeniraj_sportsku_opremu(novi_podaci)
  skeniraj_jasmin(novi_podaci)

  if not novi_podaci:
    print("Nisam uspeo da ucitam proizvode.")
    return

  broj_snizenja = 0
  for link, info in novi_podaci.items():
    radnja = info["radnja"]
    naziv = info["naziv"]
    nova_cena = info["cena"]

    if link in stara_baza:
      stara_cena = stara_baza[link]["cena"]
      if nova_cena < stara_cena:
        popust = round(((stara_cena - nova_cena) / stara_cena) * 100, 1)
        if popust >= MIN_POPUST:
          broj_snizenja += 1
          ikonica = "🧴" if radnja == "Jasmin" else "👟"
          poruka = (
              f"🔥 <b>PAD CENE ({radnja})! -{popust}%</b>\n\n"
              f"{ikonica} <b>{naziv}</b>\n"
              f"❌ Stara cena: {stara_cena:,.2f} RSD\n"
              f"✅ Nova cena: <b>{nova_cena:,.2f} RSD</b>\n\n"
              f'🔗 <a href="{link}">Pogledaj u prodavnici</a>'
          )
          posalji_telegram(poruka)

    stara_baza[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena}

  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
    json.dump(stara_baza, f, ensure_ascii=False, indent=2)

  print(f"GOTOVO! Ukupno u bazi: {len(stara_baza)} | Poslato: {broj_snizenja}")


pokreni_radar()
