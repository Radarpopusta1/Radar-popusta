 novih == 0:
        break
      time.sleep(0.8)


def pokreni_radar():
  stara_baza = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      stara_baza = json.load(f)

  novi_podaci = {}
  skeniraj_sv_mrezu(novi_podaci)
  skeniraj_planeta(novi_podaci)
  skeniraj_djak(novi_podaci)
  skeniraj_nsport(novi_podaci)
  skeniraj_jasmin(novi_podaci)

  if not novi_podaci:
    print("Nisam uspeo da ucitam proizvode.")
    return

  broj_snizenja = 0
  for link, info in novi_podaci.items():
    radnja = info["radnja"]
    naziv = info["naziv"]
    nova_cena = info["cena"]
    tag = info.get("tag", "#popust")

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
              f'🔗 <a href="{link}">Pogledaj u prodavnici</a>\n'
              f"{tag}"
          )
          posalji_telegram(poruka)

    stara_baza[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena}

  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
    json.dump(stara_baza, f, ensure_ascii=False, indent=2)

  print(f"GOTOVO! Ukupno u bazi: {len(stara_baza)} | Poslato: {broj_snizenja}")


pokreni_radar()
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


def ocisti_cenu(tekst):
  cisto = re.sub(r"[^\d,\.]", "", tekst)
  if "," in cisto and "." in cisto:
    cisto = cisto.replace(".", "").replace(",", ".")
  elif "." in cisto and len(cisto.split(".")[-1]) == 3:
    cisto = cisto.replace(".", "")
  elif "," in cisto:
    cisto = cisto.replace(",", ".")
  return float(cisto)


def skeniraj_sv_mrezu(svi_artikli):
  for ime_radnje, domen, kategorija in SV_MREZA:
    print(f"Skeniram {ime_radnje} ({kategorija})...")
    for strana in range(1, 4):
      url = "https://" + domen + kategorija + (
          "" if strana == 1 else "/page-" + str(strana - 1)
      )
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid {ime_radnje} str {strana}: {e}")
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
          try:
            cena = ocisti_cenu(cena_m.group(1))
            if link not in svi_artikli:
              svi_artikli[link] = {
                  "radnja": ime_radnje,
                  "naziv": naziv,
                  "cena": cena,
                  "tag": "#sport",
              }
              novih += 1
          except:
            pass
      if novih == 0:
        break
      time.sleep(0.8)


def skeniraj_planeta(svi_artikli):
  domen = "planetasport.rs"
  for kat in PLANETA_KATEGORIJE:
    print(f"Skeniram Planeta Sport ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid Planeta str {strana}: {e}")
        break

      stavke = re.findall(
          r'class="product-item-link"[^>]+href="([^"]+)"[^>]*>([^<]+)</a>.*?data-price-amount="([\d\.]+)"',
          html,
          re.S,
      )
      novih = 0
      for link, naziv, cena_str in stavke:
        link = link.strip()
        if link not in svi_artikli:
          svi_artikli[link] = {
              "radnja": "Planeta Sport",
              "naziv": naziv.strip(),
              "cena": float(cena_str),
              "tag": "#sport",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.8)


def skeniraj_djak(svi_artikli):
  domen = "://djaksport.com"
  for kat in DJAK_KATEGORIJE:
    print(f"Skeniram Djak Sport ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?page=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid Djak str {strana}: {e}")
        break

      stavke = re.findall(
          r'<a[^>]+href="(https://www\.djaksport\.com/[^"]+)"[^>]*title="([^"]+)"[^>]*>.*?([\d\.]+,\d{2})\s*RSD',
          html,
          re.S,
      )
      novih = 0
      for link, naziv, cena_str in stavke:
        try:
          cena = ocisti_cenu(cena_str)
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": "Đak Sport",
                "naziv": naziv.strip(),
                "cena": cena,
                "tag": "#sport",
            }
            novih += 1
        except:
          pass
      if novih == 0:
        break
      time.sleep(0.8)


def skeniraj_nsport(svi_artikli):
  domen = "www.n-sport.net"
  for kat in NSPORT_KATEGORIJE:
    print(f"Skeniram N Sport ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?page=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid N Sport str {strana}: {e}")
        break

      stavke = re.findall(
          r'<a[^>]+href="(https://www\.n-sport\.net/[^"]+)"[^>]+title="([^"]+)"[^>]*>.*?([\d\.]+)\s*RSD',
          html,
          re.S,
      )
      novih = 0
      for link, naziv, cena_str in stavke:
        try:
          cena = ocisti_cenu(cena_str)
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": "N Sport",
                "naziv": naziv.strip(),
                "cena": cena,
                "tag": "#sport",
            }
            novih += 1
        except:
          pass
      if novih == 0:
        break
      time.sleep(0.8)


def skeniraj_jasmin(svi_artikli):
  domen = "www.jasmin.rs"
  for kat in JASMIN_KATEGORIJE:
    print(f"Skeniram Jasmin ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception as e:
        print(f"Prekid Jasmin str {strana}: {e}")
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
              "tag": "#parfemi",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.8)


def pokreni_radar():
  stara_baza = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      stara_baza = json.load(f)

  novi_podaci = {}
  skeniraj_sv_mrezu(novi_podaci)
  skeniraj_planeta(novi_podaci)
  skeniraj_djak(novi_podaci)
  skeniraj_nsport(novi_podaci)
  skeniraj_jasmin(novi_podaci)

  if not novi_podaci:
    print("Nisam uspeo da ucitam proizvode.")
    return

  broj_snizenja = 0
  for link, info in novi_podaci.items():
    radnja = info["radnja"]
    naziv = info["naziv"]
    nova_cena = info["cena"]
    tag = info.get("tag", "#popust")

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
              f'🔗 <a href="{link}">Pogledaj u prodavnici</a>\n'
              f"{tag}"
          )
          posalji_telegram(poruka)

    stara_baza[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena}

  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
    json.dump(stara_baza, f, ensure_ascii=False, indent=2)

  print(f"GOTOVO! Ukupno u bazi: {len(stara_baza)} | Poslato: {broj_snizenja}")


pokreni_radar()
