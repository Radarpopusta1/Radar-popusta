import dodaci
import gzip, json, os, re, time, urllib.parse, urllib.request

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"
BAZA_FAJL = "prodavnice_cene.json"
MIN_POPUST = 10
DM_KATEGORIJE = ["010000", "020000", "030000", "040000", "050000"]

SV_MREZA = [
    ("Buzz", "www.buzzsneakers.rs", "/patike"),
    ("Buzz", "www.buzzsneakers.rs", "/odeca"),
    ("Sport Vision", "www.sportvision.rs", "/patike"),
    ("Sport Vision", "www.sportvision.rs", "/odeca"),
    ("Extra Sports", "www.extrasports.com", "/SRB_rs/patike"),
    ("Extra Sports", "www.extrasports.com", "/SRB_rs/odeca"),
    ("Tike", "www.tike.rs", "/patike"),
    ("Run n More", "www.runnmore.com", "/patike"),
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
def nadji_sliku(link):
    s_uni = dodaci.nadji_sliku_uni(link, skini_stranicu)
    if s_uni: return s_uni
    s_pw = dodaci.nadji_sliku_pw(link)
    if s_pw: return s_pw
    try:
        html = skini_stranicu(link)
        if not html:
            return ""
        obrasci = [
            r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
            r'"image"\s*:\s*\\[?\s*"(https?://[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"',
            r'<img[^>]+(?:data-src|src)=["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']'
        ]
        for obr in obrasci:
            for m in re.finditer(obr, html, re.I):
                slika = m.group(1).strip()
                if any(x in slika.lower() for x in ["logo", "icon", "sprite", "banner", "svg", "1x1", "pixel", "noimage", "no-image"]):
                    continue
                if slika.startswith("//"):
                    slika = "https:" + slika
                elif slika.startswith("/"):
                    delovi = urllib.parse.urlsplit(link)
                    slika = f"{delovi.scheme}://{delovi.netloc}{slika}"
                if slika.startswith("http"):
                    return slika
    except Exception:
        pass
    return ""

def posalji_telegram(tekst, soba_id=None, link=None):
    domen = "api.telegram.org"
    slika = nadji_sliku(link) if link else ""
    if slika:
        try:
            req_img = urllib.request.Request(slika, headers={"User-Agent": "Mozilla/5.0", "Referer": link or slika})
            img_bytes = urllib.request.urlopen(req_img, timeout=12).read()
            if len(img_bytes) > 1500:
                bnd = "----RadarBoundary7MA4YWxkTrZu0gW"
                crlf = bytes([13, 10])
                delovi = []
                polja = {"chat_id": str(CHAT_ID), "caption": tekst, "parse_mode": "HTML"}
                if soba_id:
                    polja["message_thread_id"] = str(soba_id)
                for k, v in polja.items():
                    delovi.append(("--" + bnd).encode("utf-8") + crlf + ("Content-Disposition: form-data; name="" + k + """).encode("utf-8") + crlf + crlf + v.encode("utf-8") + crlf)
                delovi.append((b"--" + bnd.encode() + crlf + b"Content-Disposition: form-data; name=photo; filename=slika.jpg" + crlf + b"Content-Type: image/jpeg" + crlf + crlf + img_bytes + crlf + b"--" + bnd.encode() + b"--" + crlf))
                body = b"".join(delovi)
                url = "https://" + domen + "/bot" + TOKEN + "/sendPhoto"
                zahtev = urllib.request.Request(url, data=body, headers={"Content-Type": "multipart/form-data; boundary=" + bnd})
                with urllib.request.urlopen(zahtev, timeout=20) as odgovor:
                    return json.loads(odgovor.read().decode("utf-8"))
        except Exception:
            pass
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
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "sr-RS,sr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip",
        "Referer": "https://google.rs",
    }
    kandidati = [url]
    if "://" in url and "://www." not in url:
        kandidati.append(url.replace("://", "://www.", 1))

    for meta_url in kandidati:
        try:
            zahtev = urllib.request.Request(meta_url, headers=zaglavlje)
            with urllib.request.urlopen(zahtev, timeout=15) as odgovor:
                podaci = odgovor.read()
                if odgovor.info().get("Content-Encoding") == "gzip":
                    podaci = gzip.decompress(podaci)
                html = podaci.decode("utf-8", errors="ignore")
                if len(html) > 2500 and ("RSD" in html or "din" in html or "€" in html or "price" in html):
                    return html
        except Exception:
            pass

    # Rezervni citac za sajtove koji traze JavaScript (ePonuda, Cenoteka, IKEA, JYSK...)
    try:
        jina_url = f"https://jina.ai{url}"
        zahtev_jina = urllib.request.Request(jina_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(zahtev_jina, timeout=20) as odgovor:
            return odgovor.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

def ocisti_cenu(tekst):
  cisto = re.sub(r"[^\d,\.]", "", tekst)
  if "," in cisto and "." in cisto:
    cisto = cisto.replace(".", "").replace(",", ".")
  elif "." in cisto and len(cisto.split(".")[-1]) == 3:
    cisto = cisto.replace(".", "")
  elif "," in cisto:
    cisto = cisto.replace(",", ".")
  return float(cisto)


def skeniraj_sv_mrezu(baza):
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
            if link not in baza:
              baza[link] = {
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


def skeniraj_magento(ime_radnje, domen, kategorije, baza):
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
        if link not in baza:
          baza[link] = {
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
def skeniraj_djak_nsport(baza):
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
            if link not in baza:
              baza[link] = {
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


def skeniraj_decathlon(baza):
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
      if link not in baza:
        baza[link] = {
            "radnja": "Decathlon",
            "naziv": naziv.strip(),
            "cena": float(cena_str),
            "tag": "#sport",
        }
    time.sleep(0.6)


def skeniraj_jasmin(baza):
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
        if kljuc not in baza:
          baza[kljuc] = {
              "radnja": "Jasmin",
              "naziv": cist_naziv,
              "cena": float(cena_str),
              "tag": "#parfemi",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.6)
def izvuci_artikle_univerzalno(html, domen, radnja, tag, baza, je_putovanje=False):
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            pod = json.loads(m.group(1).strip())
            stavke = pod if isinstance(pod, list) else [pod]
            for st in stavke:
                if isinstance(st, dict) and st.get("@type") == "Product":
                    naziv = str(st.get("name", "")).strip()
                    ponuda = st.get("offers", {})
                    if isinstance(ponuda, list) and ponuda:
                        ponuda = ponuda[0]
                    cena_raw = ponuda.get("price") if isinstance(ponuda, dict) else None
                    link_raw = ponuda.get("url") if isinstance(ponuda, dict) else st.get("url", "")
                    if naziv and cena_raw and link_raw:
                        cena = float(str(cena_raw).replace(",", "."))
                        if cena > 100:
                            baza[str(link_raw)] = {"radnja": radnja, "naziv": naziv[:120], "cena": cena, "tag": tag}
        except Exception:
            pass

    if not html:
        return

    # 1. Cita JSON-LD i meta/data-price atribute (IKEA, Gigatron, BC Group, CT Shop, ePonuda)
    json_stavke = re.findall(
        r'"name"\s*:\s*"([^"]{5,120})".{0,500}?"price"\s*:\s*"?(\d+(?:\.\d+)?)"?',
        html,
        re.S,
    )
    for naziv_raw, cena_str in json_stavke:
        try:
            naziv = naziv_raw.encode("utf-8").decode("unicode_escape", errors="ignore").strip()
            cena = float(cena_str)
            if cena < 50 or len(naziv) < 5:
                continue
            kljuc = f"{domen}/#{radnja}-{naziv[:40]}"
            if kljuc not in baza:
                baza[kljuc] = {
                    "radnja": radnja,
                    "naziv": naziv,
                    "cena": cena,
                    "valuta": "EUR" if je_putovanje and cena < 2000 else "RSD",
                    "tag": tag,
                }
        except Exception:
            pass

    # 2. Cita kartice proizvoda (i HTML <a> i Markdown [Naziv](link) iz r.jina.ai)
    blokovi = re.findall(
        r'<a[^>]+href=[\'"]([^\'"]+)[\'"][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href|$)',
        html,
        re.S,
    )
    for href, unutra_html, posle_html in blokovi:
        if any(x in href.lower() for x in ["javascript:", "mailto:", "tel:", "#", "facebook", "instagram", "youtube", "login", "korpa", "cart"]):
            continue
        naziv = re.sub(r"<[^>]+>", " ", unutra_html).strip()
        naziv = re.sub(r"\s+", " ", naziv)
        naziv_cist = re.sub(r"\d[\d\s.,]{1,12}\s*(?:RSD|din\.?|€|EUR).*", "", naziv, flags=re.I).strip()
        if len(naziv_cist) < 5 or len(naziv_cist) > 130:
            continue

        tekst_za_cenu = unutra_html + " " + posle_html[:600]
        if je_putovanje:
            cene_eur = re.findall(r"(\d{2,4}(?:[.,]\d{1,2})?)\s*(?:€|EUR|evra)", tekst_za_cenu, re.I)
            cene_rsd = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", tekst_za_cenu, re.I)
            if cene_eur:
                cena_val = float(cene_eur[-1].replace(",", "."))
                valuta = "EUR"
            elif cene_rsd:
                cena_val = ocisti_cenu(cene_rsd[-1].replace(" ", ""))
                valuta = "RSD"
            else:
                continue
            if cena_val <= 15:
                continue
        else:
            cene = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", tekst_za_cenu, re.I)
            if not cene:
                continue
            cena_val = ocisti_cenu(cene[-1].replace(" ", ""))
            valuta = "RSD"
            if cena_val < 50:
                continue

        link = href if href.startswith("http") else domen.rstrip("/") + "/" + href.lstrip("/")
        if link not in baza:
            baza[link] = {
                "radnja": radnja,
                "naziv": naziv_cist,
                "cena": cena_val,
                "valuta": valuta,
                "tag": tag,
            }

    # 3. Cita Markdown [Naziv](link) koji vraca r.jina.ai
    md_stavke = re.findall(r"\[([^\]]{5,120})\]\((https?://[^\s\)]+)\)(.{0,350})", html, re.S)
    for naziv_raw, link, posle_md in md_stavke:
        if any(x in link.lower() for x in ["facebook", "instagram", "youtube", "login", "korpa", "cart", "mailto:", "tel:"]):
            continue
        naziv_cist = re.sub(r"\s+", " ", naziv_raw).strip()
        cene = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", posle_md, re.I)
        if not cene or link in baza:
            continue
        cena_val = ocisti_cenu(cene[-1].replace(" ", ""))
        if cena_val >= 50:
            baza[link] = {
                "radnja": radnja,
                "naziv": naziv_cist,
                "cena": cena_val,
                "valuta": "RSD",
                "tag": tag,
            }
DM_KATEGORIJE = ["010000", "020000", "030000", "040000", "050000"]

def skeniraj_dm(baza):
    for kat in DM_KATEGORIJE:
        print(f"Skeniram dm ({kat})...")
        try:
            url = f"https://dm.rs{kat}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                podaci = json.loads(r.read().decode("utf-8"))
            for p in podaci.get("products", []):
                naziv = f"{p.get('brandName', '')} {p.get('title', '')}".strip()
                cena_obj = p.get("price", {})
                cena = float(cena_obj.get("price", {}).get("value", 0))
                rel_url = p.get("relativeUrl", "")
                if naziv and cena > 50 and rel_url:
                    link = f"https://dm.rs{rel_url}"
                    baza[link] = {
                        "radnja": "dm drogerie",
                        "naziv": naziv,
                        "cena": cena,
                        "valuta": "RSD",
                        "tag": "#parfemi",
                    }
        except Exception:
            pass
        time.sleep(0.4)
            

PLAYWRIGHT_SAJTOVI = [
    ("Ananas Tehnika", "https://ananas.rs", "/kategorije/tehnika", "#tehnika"),
    ("Ananas Telefoni", "https://ananas.rs", "/kategorije/mobilni-telefoni", "#tehnika"),
    ("Ananas Bebe", "https://ananas.rs", "/kategorije/bebe", "#bebe"),
    ("Ananas Igračke", "https://ananas.rs", "/kategorije/igracke", "#igracke"),
    ("Ananas Kuća", "https://ananas.rs", "/kategorije/kuca-i-basta", "#kuca"),
    ("Ananas Alati", "https://ananas.rs", "/kategorije/alati", "#alati"),
    ("Ananas Parfemi", "https://ananas.rs", "/kategorije/parfemi", "#parfemi"),
    ("Shoppster", "https://shoppster.rs", "/c/F0101", "#tehnika"),
    ("Shoppster", "https://shoppster.rs", "/c/F04", "#kuca"),
    ("Shoppster", "https://shoppster.rs", "/c/F06", "#igracke"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/zene", "#moda"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/muskarci", "#moda"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/deca", "#bebe"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/kuca", "#kuca"),
    ("Pepco", "https://pepco.rs", "/proizvodi/zene/", "#moda"),
    ("Pepco", "https://pepco.rs", "/proizvodi/deca/", "#bebe"),
    ("Pepco", "https://pepco.rs", "/proizvodi/kuca/", "#kuca"),
    ("ePonuda", "https://eponuda.com", "/mobilni-telefoni-cene", "#tehnika"),
    ("ePonuda", "https://eponuda.com", "/televizori-cene", "#tehnika"),
    ("Cenoteka", "https://cenoteka.rs", "/akcije", "#hrana"),
    ("Movem", "https://movem.rs", "/muskarci", "#moda"),
    ("Tom Tailor", "https://tom-tailor.rs", "/zene", "#moda"),
    ("Legend", "https://legend.rs", "/zene", "#moda"),
]


def skeniraj_sa_chromeom(baza):
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        opts = Options()
        opts.binary_location = "/data/data/com.termux/files/usr/bin/chromium-browser"
        opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        driver = webdriver.Chrome(service=Service("/data/data/com.termux/files/usr/bin/chromedriver"), options=opts)
        driver.set_page_load_timeout(25)
        for radnja, domen, kat, tag in PLAYWRIGHT_SAJTOVI:
            print(f"Chrome skenira {radnja} ({kat})...")
            try:
                driver.get(f"{domen}{kat}")
                time.sleep(2)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                time.sleep(1.5)
                izvuci_artikle_univerzalno(driver.page_source, domen, radnja, tag, {})
            except Exception:
                pass
        driver.quit()
    except Exception as e:
        print(f"Chrome greska: {e}")


def skeniraj_bebe(baza):
    skeniraj_sa_chromeom(baza)


def skeniraj_cenoteku(baza):
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        opts = Options()
        opts.binary_location = "/data/data/com.termux/files/usr/bin/chromium-browser"
        opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        driver = webdriver.Chrome(service=Service("/data/data/com.termux/files/usr/bin/chromedriver"), options=opts)
        driver.set_page_load_timeout(25)
        kategorije = ["/kategorija/kafa", "/kategorija/deterdzenti-za-ves", "/kategorija/pelene", "/kategorija/mleko", "/kategorija/ulje"]
        for kat in kategorije:
            print(f"Chrome skenira Cenoteka ({kat})...")
            try:
                driver.get("https://cenoteka.rs" + kat)
                time.sleep(3)
                izvuci_artikle_univerzalno(driver.page_source, "https://cenoteka.rs", "Cenoteka Marketi", "#hrana", {})
            except Exception:
                pass
        driver.quit()
    except Exception as e:
        print(f"Cenoteka Chrome info: {e}")

def skeniraj_tehniku(baza):
    pass


def skeniraj_igracke(baza):
    pass


def skeniraj_modu(baza):
    pass


def skeniraj_putovanja(baza):
    pass


def skeniraj_dekor_i_alate(baza):
    pass

def pokreni_radar():
  baza_tg = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      txt_f = f.read().strip(); baza_tg = json.JSONDecoder().raw_decode(txt_f)[0] if txt_f else {}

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
      
        if link in baza_tg:
          stara_cena = baza_tg[link]["cena"]
          popust = 0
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
              ikonica, soba_id, prag = "🧸", 4, 20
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
                posalji_telegram(poruka, soba_id, link=link)

        baza_tg[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena, "valuta": valuta, "tag": tag}
  for link, info in novi_podaci.items():
        if link not in baza_tg:
            baza_tg[link] = info
  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
          json.dump(baza_tg, f, ensure_ascii=False, indent=2)

          pass
          dodaci.pokreni_dodatke(TOKEN, posalji_telegram, skini_stranicu, {}); pass; dodaci.proveri_kataloge(posalji_telegram, skini_stranicu); dodaci.proveri_putovanja(posalji_telegram, skini_stranicu)
          poslato_iz_baze = 0
po_sobi = {}
poslato_iz_baze = 0
po_sobi = {}
baza_tg = json.load(open("prodavnice_cene.json", encoding="utf-8"))
for u_link, item in list(baza_tg.items()):
    if not isinstance(item, dict) or item.get("poslato_tg"): continue
    c = float(item.get("cena", 0) or 0)
    sc = float(item.get("stara_cena", 0) or 0)
    tg = item.get("tag", "#tehnika")
    if sc > c * 1.08 and po_sobi.get(tg, 0) < 2 and poslato_iz_baze < 18:
        pop = int(round((sc - c) / sc * 100))
        msg = f"🔥 <b>{item.get('naziv','Akcija')}</b>\n🏪 {item.get('radnja','Prodavnica')}\n❌ Stara cena: <s>{int(sc):,} RSD</s>\n✅ <b>Nova cena: {int(c):,} RSD (-{pop}%)</b>\n👉 <a href='{u_link}'>Pogledaj ponudu</a>"
        if posalji_telegram(msg + " " + tg, soba_id={"#tehnika": 6, "#parfemi": 3, "#apoteka": 274, "#market": 5, "#kuca": 250, "#bebe": 4, "#putovanja": 8, "#patike": 2, "#moda": 9, "#auto": 271}.get(tg, 6), link=u_link):
            item["poslato_tg"] = True
            po_sobi[tg] = po_sobi.get(tg, 0) + 1
            poslato_iz_baze += 1
json.dump(baza_tg, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"IZ BAZE POSLATO U TELEGRAM: {poslato_iz_baze}")
print(f"GOTOVO! Ukupno u bazi: {len(baza_tg)} | Poslato: {poslato_iz_baze}")

if __name__=="__main__":
    pokreni_radar()
              
