import gzip, json, os, re, time, urllib.parse, urllib.request

TOKEN = "9257508899:AAG5_jnKOzXCOjwX3Vbkk9dCEz0-pJjuSng"
CHAT_ID = "-1005933881365"
BAZA_FAJL = "prodavnice_cene.json"
MIN_POPUST = 20

SV_MREZA = [
    ("Buzz", "www.buzzsneakers.rs", "/patike"),
    ("Buzz", "www.buzzsneakers.rs", "/odeca"),
    ("Sport Vision", "www.sportvision.rs", "/patike"),
    ("Sport Vision", "www.sportvision.rs", "/odeca"),
    ("Extra Sports", "://extrasports.com", "/SRB_rs/patike"),
    ("Extra Sports", "://extrasports.com", "/SRB_rs/odeca"),
    ("Tike", "www.tike.rs", "/patike"),
    ("Run n More", "://runnmore.com", "/patike"),
]

PLANETA_KATEGORIJE = ["/muskarci/obuca/patike.html", "/zene/obuca/patike.html"]
DJAK_KATEGORIJE = ["/patike", "/odeca"]
NSPORT_KATEGORIJE = ["/patike", "/odeca"]
INTERSPORT_KATEGORIJE = ["/patike", "/odeca"]
BEOSPORT_KATEGORIJE = ["/muskarci/obuca/patike", "/zene/obuca/patike"]
DECATHLON_KATEGORIJE = ["/17034-muska-obuca", "/17035-zenska-obuca"]
JASMIN_KATEGORIJE = ["/parfemi.html", "/sminka.html"]
LILLY_KATEGORIJE = [
    "/parfemi-i-toaletne-vode",
    "/sminka",
    "/lepota-i-nega/nega-lica",
    "/lepota-i-nega/nega-tela",
    "/lepota-i-nega/nega-kose",
    "/domacinstvo/pranje-vesa",
    "/domacinstvo/ciscenje",
    "/decji-kutak",
]

DM_UPITI = [
    "parfem",
    "krema",
    "sampon",
    "pampers",
    "deterdzent",
    "omeksivac",
    "dezodorans",
    "gel za tusiranje",
    "pasta za zube",
]
OFFICESHOES_KATEGORIJE = ["/patike"]
SHOESTAR_KATEGORIJE = ["/patike"]
BEBE_SAJTOVI = [
    ("Aksa", "https://www.aksa.rs", "/kolica-i-autosedista"),
    ("Aksa", "https://www.aksa.rs", "/auto-sedista"),
    ("Aksa", "https://www.aksa.rs", "/oprema-za-bebe"),
    ("Dexy Co", "https://www.dexy.co.rs", "/oprema"),
    ("Dexy Co", "https://www.dexy.co.rs", "/odeca/uzrast-0-36-meseci"),
    ("Menda", "https://www.menda.rs", "/bebi-oprema"),
    ("Menda", "https://www.menda.rs", "/decija-moda/odeca-za-bebe"),
    ("Kids Land", "https://kidsland.rs", "/oprema-za-bebe.html"),
]
CENOTEKA_KATEGORIJE = [
    "/proizvodi/kafa-i-caj/kafa",
    "/proizvodi/meso-i-mesne-preradjevine/sveze-meso",
    "/proizvodi/meso-i-mesne-preradjevine/trajni-suhomesnati-proizvodi",
    "/proizvodi/mlecni-proizvodi/mleko",
    "/proizvodi/mlecni-proizvodi/sirevi",
    "/proizvodi/slatkisi-i-grickalice/cokolade",
    "/proizvodi/osnovne-namirnice/ulje",
]  
IGRACKE_SAJTOVI = [
    ("Pertini", "https://pertinionline.com", "/igracke"),
    ("Pertini", "https://pertinionline.com", "/drustvene-igre"),
    ("Dexy Co Igračke", "https://www.dexy.co.rs", "/igracke"),
    ("Dexy Co Igračke", "https://www.dexy.co.rs", "/lego"),
    ("Kocka Kockica", "https://kockakockica.rs", "/lego-kocke"),
    ("Lavirint", "https://lavirint.rs", "/igracke"),
    ("Oddo Igračke", "https://oddoigracke.rs", "/igracke"),
]
def posalji_telegram(tekst, soba_id=None):
  domen = "api.telegram.org"
  url = "https://" + domen + "/bot" + TOKEN + "/sendMessage"
  parametri = {"chat_id": CHAT_ID, "text": tekst, "parse_mode": "HTML"}
  if soba_id:
    parametri["message_thread_id"] = soba_id
  podaci = urllib.parse.urlencode(parametri).encode("utf-8")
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
      except Exception:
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
          try:
            cena = ocisti_cenu(cena_m.group(1))
            if link not in svi_artikli:
              svi_artikli[link] = {
                  "radnja": ime_radnje,
                  "naziv": link_m.group(2).strip(),
                  "cena": cena,
                  "tag": "#sport",
              }
              novih += 1
          except Exception:
            pass
      if novih == 0:
        break
      time.sleep(0.6)


def skeniraj_magento(ime_radnje, domen, kategorije, svi_artikli):
  for kat in kategorije:
    print(f"Skeniram {ime_radnje} ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception:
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
              "radnja": ime_radnje,
              "naziv": naziv.strip(),
              "cena": float(cena_str),
              "tag": "#sport",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.6)
              
      time.sleep(0.6)
def skeniraj_djak_nsport(svi_artikli):
  radnje = [
      ("Đak Sport", "://djaksport.com", DJAK_KATEGORIJE, r"([\d\.]+,\d{2})\s*RSD"),
      ("N Sport", "www.n-sport.net", NSPORT_KATEGORIJE, r"([\d\.]+)\s*RSD"),
  ]
  for ime_radnje, domen, kategorije, cena_regex in radnje:
    for kat in kategorije:
      print(f"Skeniram {ime_radnje} ({kat})...")
      for strana in range(1, 4):
        url = "https://" + domen + kat + "?page=" + str(strana)
        try:
          html = skini_stranicu(url)
        except Exception:
          break
        obrazac = (
            r'<a[^>]+href="(https://'
            + re.escape(domen)
            + r'/[^"]+)"[^>]*title="([^"]+)"[^>]*>.*?'
            + cena_regex
        )
        stavke = re.findall(obrazac, html, re.S)
        novih = 0
        for link, naziv, cena_str in stavke:
          try:
            cena = ocisti_cenu(cena_str)
            if link not in svi_artikli:
              svi_artikli[link] = {
                  "radnja": ime_radnje,
                  "naziv": naziv.strip(),
                  "cena": cena,
                  "tag": "#sport",
              }
              novih += 1
          except Exception:
            pass
        if novih == 0:
          break
        time.sleep(0.6)


def skeniraj_decathlon(svi_artikli):
  domen = "www.decathlon.rs"
  for kat in DECATHLON_KATEGORIJE:
    print(f"Skeniram Decathlon ({kat})...")
    try:
      html = skini_stranicu("https://" + domen + kat)
    except Exception:
      break
    stavke = re.findall(
        r'"name":"([^"]+)","offers":\{"@type":"Offer","price":"([\d\.]+)"[^}]*"url":"(https://www\.decathlon\.rs/[^"]+)"',
        html,
    )
    for naziv, cena_str, link in stavke:
      if link not in svi_artikli:
        svi_artikli[link] = {
            "radnja": "Decathlon",
            "naziv": naziv.strip(),
            "cena": float(cena_str),
            "tag": "#sport",
        }
    time.sleep(0.6)


def skeniraj_jasmin(svi_artikli):
  domen = "www.jasmin.rs"
  for kat in JASMIN_KATEGORIJE:
    print(f"Skeniram Jasmin ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception:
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
      time.sleep(0.6)
def skeniraj_bebe(svi_artikli):
  for radnja, domen, kat in BEBE_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    for str_br in range(1, 3):
      url = (
          f"{domen}{kat}"
          if str_br == 1
          else f"{domen}{kat}/page-{str_br}"
          if "aksa" in domen
          else f"{domen}{kat}?p={str_br}"
      )
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 8 or len(naziv) > 120:
            continue
          cene = re.findall(
              r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)",
              ostatak,
              re.I,
          )
          if not cene:
            continue
          link = href if href.startswith("http") else domen + href
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": radnja,
                "naziv": naziv,
                "cena": ocisti_cenu(cene[-1]),
                "tag": "#bebe",
            }
      except Exception:
        pass
      time.sleep(0.5)




def skeniraj_dm(svi_artikli):
  for pojam in DM_UPITI:
    print(f"Skeniram dm ({pojam})...")
    url = (
        "https://dmtech.com"
        + urllib.parse.quote(pojam)
        + "&pageSize=40&currentPage=0"
    )
    try:
      podaci = json.loads(skini_stranicu(url))
      for p in podaci.get("products", []):
        naziv = p.get("brandName", "") + " " + p.get("title", "")
        rel_link = p.get("relativeProductUrl", "")
        cena = p.get("price", {}).get("value")
        if rel_link and cena:
          link = "https://dm.rs" + rel_link
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": "dm",
                "naziv": naziv.strip(),
                "cena": float(cena),
                "tag": "#drogerija",
            }
    except Exception:
      pass
    time.sleep(0.6)
def skeniraj_cenoteku(svi_artikli):
  domen = "https://cenoteka.rs"
  for kat in CENOTEKA_KATEGORIJE:
    print(f"Skeniram Cenoteku ({kat})...")
    for str_br in range(1, 3):
      url = f"{domen}{kat}" if str_br == 1 else f"{domen}{kat}?page={str_br}"
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\'](/artikal/[^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=["\']/artikal/|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 4 or len(naziv) > 120:
            continue
          cene = re.findall(r"(\d{1,3}(?:\.\d{3})*,\d{2})", ostatak)
          if not cene:
            continue
          najmanja = min(ocisti_cenu(c) for c in cene)
          link = domen + href
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": "Market (Cenoteka)",
                "naziv": naziv,
                "cena": najmanja,
                "tag": "#hrana",
            }
      except Exception:
        pass
      time.sleep(0.5)
EPONUDA_KATEGORIJE = [
    "/mobilni-telefoni-cene",
    "/laptopovi-cene",
    "/televizori-cene",
    "/pametni-satovi-cene",
    "/usisivaci-cene",
    "/aparati-za-kafu-cene",
]

TEHNIKA_SAJTOVI = [
    ("BC Group", "https://bcgroup-online.com", "/laptopovi"),
    ("BC Group", "https://bcgroup-online.com", "/mobilni-telefoni"),
    ("BC Group", "https://bcgroup-online.com", "/televizori"),
    ("CT Shop", "https://ctshop.rs", "/mobilni-telefoni"),
    ("CT Shop", "https://ctshop.rs", "/laptopovi"),
    ("Monitor", "https://monitor.rs", "/laptopovi"),
    ("Monitor", "https://monitor.rs", "/monitori"),
    ("Exceed", "https://exceed.rs", "/mobilni-telefoni"),
    ("Exceed", "https://exceed.rs", "/laptopovi"),
    ("Jakov Sistem", "https://jakovsistem.com", "/laptop-racunari"),
    ("Jakov Sistem", "https://jakovsistem.com", "/televizori"),
    ("VIP House", "https://viphouse.rs", "/c/racunari/laptopovi"),
    ("Dr Techno", "https://drtechno.rs", "/bela-tehnika"),
    ("Dr Techno", "https://drtechno.rs", "/mali-kucni-aparati"),
]


def skeniraj_tehniku(svi_artikli):
  for kat in EPONUDA_KATEGORIJE:
    print(f"Skeniram ePonuda ({kat})...")
    for str_br in range(1, 3):
      url = (
          f"https://eponuda.com{kat}"
          if str_br == 1
          else f"https://eponuda.com{kat}/{str_br}"
      )
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\']([^"\']+-cena-[^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=["\'][^"\']+-cena-|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 6 or len(naziv) > 120:
            continue
          cene = re.findall(
              r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)",
              ostatak,
              re.I,
          )
          if not cene:
            continue
          najmanja = min(ocisti_cenu(c) for c in cene)
          link = (
              href
              if href.startswith("http")
              else "https://eponuda.com" + href
          )
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": "Tehnika (ePonuda)",
                "naziv": naziv,
                "cena": najmanja,
                "tag": "#tehnika",
            }
      except Exception:
        pass
      time.sleep(0.5)

  for radnja, domen, kat in TEHNIKA_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    for str_br in range(1, 3):
      url = f"{domen}{kat}" if str_br == 1 else f"{domen}{kat}?page={str_br}"
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 8 or len(naziv) > 120:
            continue
          cene = re.findall(
              r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)",
              ostatak,
              re.I,
          )
          if not cene:
            continue
          link = href if href.startswith("http") else domen + href
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": radnja,
                "naziv": naziv,
                "cena": ocisti_cenu(cene[-1]),
                "tag": "#tehnika",
            }
      except Exception:
        pass
      time.sleep(0.5)
def skeniraj_igracke(svi_artikli):
  for radnja, domen, kat in IGRACKE_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    for str_br in range(1, 3):
      url = (
          f"{domen}{kat}" if str_br == 1 else f"{domen}{kat}?page={str_br}"
      )
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 6 or len(naziv) > 120:
            continue
          cene = re.findall(
              r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)",
              ostatak,
              re.I,
          )
          if not cene:
            continue
          link = href if href.startswith("http") else domen + href
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": radnja,
                "naziv": naziv,
                "cena": ocisti_cenu(cene[-1]),
                "tag": "#igracke",
            }
      except Exception:
        pass
      time.sleep(0.5)
MODA_SAJTOVI = [
    ("Fashion & Friends", "https://fashionandfriends.com", "/rs/zene/odeca"),
    (
        "Fashion & Friends",
        "https://fashionandfriends.com",
        "/rs/muskarci/odeca",
    ),
    ("Remiks", "https://remiks.com", "/zene/odeca"),
    ("Remiks", "https://remiks.com", "/muskarci/odeca"),
    ("XYZ Fashion", "https://xyzfashionstore.com", "/rs/zene"),
    ("XYZ Fashion", "https://xyzfashionstore.com", "/rs/muskarci"),
    ("Movem (Levi's/Hugo)", "https://movem.rs", "/muskarci"),
    ("Movem (Levi's/Hugo)", "https://movem.rs", "/zene"),
    ("Tom Tailor", "https://tom-tailor.rs", "/muskarci"),
    ("Tom Tailor", "https://tom-tailor.rs", "/zene"),
    ("Legend", "https://legend.rs", "/zene"),
    ("Legend", "https://legend.rs", "/muskarci"),
    ("P.S. Fashion", "https://psfashion.com", "/rs/sr/odeca"),
    ("Bata", "https://bata.rs", "/zene"),
    ("Bata", "https://bata.rs", "/muskarci"),
    ("Obuća Metro", "https://obucametro.rs", "/zenska-obuca"),
    ("Obuća Metro", "https://obucametro.rs", "/muska-obuca"),
    ("Obuća Africa", "https://obucaafrica.rs", "/zenska-obuca"),
]


def skeniraj_modu(svi_artikli):
  for radnja, domen, kat in MODA_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    for str_br in range(1, 3):
      url = f"{domen}{kat}" if str_br == 1 else f"{domen}{kat}?p={str_br}"
      try:
        html = skini_stranicu(url)
        blokovi = re.findall(
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
            html,
            re.S,
        )
        for href, naslov_html, ostatak in blokovi:
          naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
          naziv = re.sub(r"\s+", " ", naziv)
          if len(naziv) < 6 or len(naziv) > 120:
            continue
          cene = re.findall(
              r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)",
              ostatak,
              re.I,
          )
          if not cene:
            continue
          link = href if href.startswith("http") else domen + href
          if link not in svi_artikli:
            svi_artikli[link] = {
                "radnja": radnja,
                "naziv": naziv,
                "cena": ocisti_cenu(cene[-1]),
                "tag": "#moda",
            }
      except Exception:
        pass
      time.sleep(0.4)
    
PUTOVANJA_SAJTOVI = [
    ("KonTiki", "https://kontiki.rs", "/last-minute"),
    ("Filip Travel", "https://filiptravel.rs", "/last-minute"),
    ("Big Blue", "https://bigblue.rs", "/last-minute"),
    ("Travelland", "https://travelland.rs", "/last-minute"),
    ("Argus Tours", "https://argus.rs", "/letovanje"),
    ("Avio karte (LowCost)", "https://jeftineaviokarte.rs", ""),
    ("Avio karte (Avio.rs)", "https://avio.rs", "/akcije-i-promocije"),
]


def skeniraj_putovanja(svi_artikli):
  for radnja, domen, kat in PUTOVANJA_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    url = f"{domen}{kat}"
    try:
      html = skini_stranicu(url)
      blokovi = re.findall(
          r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
          html,
          re.S,
      )
      for href, naslov_html, ostatak in blokovi:
        naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
        naziv = re.sub(r"\s+", " ", naziv)
        if len(naziv) < 8 or len(naziv) > 120:
          continue
        cene_eur = re.findall(
            r"(\d{2,4}(?:[.,]\d{1,2})?)\s*(?:€|EUR|evra)", ostatak, re.I
        )
        cene_rsd = re.findall(
            r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)", ostatak, re.I
        )
        if cene_eur:
          cena_val = float(cene_eur[-1].replace(",", "."))
          valuta = "EUR"
        elif cene_rsd:
          cena_val = ocisti_cenu(cene_rsd[-1])
          valuta = "RSD"
        else:
          continue
        if cena_val <= 15:
          continue
        link = href if href.startswith("http") else domen + href
        if link not in svi_artikli:
          svi_artikli[link] = {
              "radnja": radnja,
              "naziv": naziv,
              "cena": cena_val,
              "valuta": valuta,
              "tag": "#putovanja",
          }
    except Exception:
      pass
    time.sleep(0.5)
      DEKOR_ALATI_SAJTOVI = [
    ("JYSK", "https://jysk.rs", "/spavaca-soba", "dekor"),
    ("JYSK", "https://jysk.rs", "/dnevna-soba", "dekor"),
    ("Emmezeta", "https://emmezeta.rs", "/dekoracija", "dekor"),
    ("Forma Ideale", "https://formaideale.rs", "/artikli/akcija", "dekor"),
    ("IKEA Srbija", "https://ikea.com", "/rs/sr/offers", "dekor"),
    ("Lesnina XXXL", "https://xxxlesnina.rs", "/c/dekoracije", "dekor"),
    ("Woby Haus", "https://wobyhaus.co.rs", "/alati", "alati"),
    ("Okov", "https://okov.rs", "/sr/alati", "alati"),
    ("Uradi Sam", "https://uradi-sam.rs", "/alati", "alati"),
    ("Crafter", "https://crafter.rs", "/alati", "alati"),
]


def skeniraj_dekor_i_alate(svi_artikli):
  for radnja, domen, kat, tip in DEKOR_ALATI_SAJTOVI:
    print(f"Skeniram {radnja} ({kat})...")
    url = f"{domen}{kat}"
    try:
      html = skini_stranicu(url)
      blokovi = re.findall(
          r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href=|$)',
          html,
          re.S,
      )
      for href, naslov_html, ostatak in blokovi:
        naziv = re.sub(r"<[^>]+>", " ", naslov_html).strip()
        naziv = re.sub(r"\s+", " ", naziv)
        if len(naziv) < 8 or len(naziv) > 120:
          continue
        cene = re.findall(
            r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)", ostatak, re.I
        )
        if not cene:
          continue
        link = href if href.startswith("http") else domen + href
        if link not in svi_artikli:
          svi_artikli[link] = {
              "radnja": radnja,
              "naziv": naziv,
              "cena": ocisti_cenu(cene[-1]),
              "tag": "#kuca" if tip == "dekor" else "#alati",
          }
    except Exception:
      pass
    time.sleep(0.5)
def pokreni_radar():
  stara_baza = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      stara_baza = json.load(f)

  novi_podaci = {}
  skeniraj_sv_mrezu(novi_podaci)
  skeniraj_magento(
      "Planeta Sport", "planetasport.rs", PLANETA_KATEGORIJE, novi_podaci
    )
  skeniraj_magento(
      "Intersport", "www.intersport.rs", INTERSPORT_KATEGORIJE, novi_podaci
    )
  skeniraj_magento(
      "Beosport", "www.beosport.com", BEOSPORT_KATEGORIJE, novi_podaci
    )
  skeniraj_magento(
      "Office Shoes", "www.officeshoes.rs", OFFICESHOES_KATEGORIJE, novi_podaci
    )
  skeniraj_magento(
      "ShoeStar", "www.shoestar.rs", SHOESTAR_KATEGORIJE, novi_podaci
    ) 
  skeniraj_djak_nsport(novi_podaci)
  skeniraj_decathlon(novi_podaci)
  skeniraj_jasmin(novi_podaci)
  skeniraj_magento(
        "Lilly Drogerie", "shop.lilly.rs", LILLY_KATEGORIJE, novi_podaci
    )
  skeniraj_dm(novi_podaci)
  skeniraj_bebe(novi_podaci)
  skeniraj_cenoteku(novi_podaci)
  skeniraj_tehniku(novi_podaci)
  skeniraj_igracke(novi_podaci)
  skeniraj_modu(novi_podaci)
  skeniraj_putovanja(novi_podaci)
  skeniraj_dekor_i_alate(novi_podaci)
  if not novi_podaci:
    print("Nisam uspeo da ucitam proizvode.")
    return

  broj_snizenja = 0
  for link, info in novi_podaci.items():
        radnja = info["radnja"]
        naziv = info["naziv"]
        nova_cena = info["cena"]
        valuta = info.get("valuta", "RSD")
        tag = info.get("tag", "#popust")
      

        1. ипни иконицу за копирање у горњем десном углу сивог оквира) и налепи га на ред 745:
python
        if link in stara_baza:
          stara_cena = stara_baza[link]["cena"]
          if nova_cena < stara_cena:
            popust = round(((stara_cena - nova_cena) / stara_cena) * 100, 1)
            if radnja in ["Jasmin", "Lilly Drogerie", "dm"]:
              ikonica, soba_id, prag = "🧴", 3, 20
            elif radnja in ["Aksa", "Dexy Co", "Menda", "Kids Land"]:
              ikonica, soba_id, prag = "🍼", 4, 20
            elif radnja in [
                "Market (Cenoteka)",
                "JYSK",
                "Emmezeta",
                "Forma Ideale",
                "IKEA Srbija",
                "Lesnina XXXL",
            ]:
              ikonica, soba_id, prag = "🏠", 5, 25
            elif radnja in [
                "Tehnika (ePonuda)",
                "BC Group",
                "CT Shop",
                "Monitor",
                "Exceed",
                "Jakov Sistem",
                "VIP House",
                "Dr Techno",
                "Woby Haus",
                "Okov",
                "Uradi Sam",
                "Crafter",
            ]:
              ikonica, soba_id, prag = "💻", 6, 15
            elif radnja in [
                "Pertini",
                "Dexy Co Igračke",
                "Kocka Kockica",
                "Lavirint",
                "Oddo Igračke",
            ]:
              ikonica, soba_id, prag = "🧸", 7, 20
            elif radnja in [
                "KonTiki",
                "Filip Travel",
                "Big Blue",
                "Travelland",
                "Argus Tours",
                "Avio karte (LowCost)",
                "Avio karte (Avio.rs)",
            ]:
              ikonica, soba_id, prag = "✈️", 8, 15
            elif radnja in [
                "Fashion & Friends",
                "Remiks",
                "XYZ Fashion",
                "Movem (Levi's/Hugo)",
                "Tom Tailor",
                "Legend",
                "P.S. Fashion",
                "Bata",
                "Obuća Metro",
                "Obuća Africa",
            ]:
              ikonica, soba_id, prag = "👗", 9, 25
            else:
              ikonica, soba_id, prag = "👟", 2, 25

            if popust >= prag:
              broj_snizenja += 1
              poruka = (
                  f"🔥 <b>PAD CENE ({radnja}) -{popust}%</b>\n\n"
                  f"{ikonica} <b>{naziv}</b>\n"
                  f"❌ Stara cena: {stara_cena:,.2f} {valuta}\n"
                  f"✅ Nova cena: <b>{nova_cena:,.2f} {valuta}</b>\n"
                  f'👉 <a href="{link}">Pogledaj ponudu</a>\n'
                  f"{tag}"
              )
              posalji_telegram(poruka, soba_id)
                
            stara_baza[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena}
    

  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
    json.dump(stara_baza, f, ensure_ascii=False, indent=2)

  print(f"GOTOVO! Ukupno u bazi: {len(stara_baza)} | Poslato: {broj_snizenja}")


pokreni_radar()
