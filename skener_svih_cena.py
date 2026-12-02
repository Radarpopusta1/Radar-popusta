import subprocess, sys

try:

    import bs4

except ImportError:

    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "beautifulsoup4"])



import re, json, urllib.request

from bs4 import BeautifulSoup



def ocisti_cenu(txt):

    t = re.sub(r"[^0-9.,]", "", str(txt)).strip()

    if not t: return 0.0

    if "," in t and "." in t:

        if t.rfind(",") > t.rfind("."): t = t.replace(".", "").replace(",", ".")

        else: t = t.replace(",", "")

    elif "," in t:

        d = t.split(",")

        t = ("".join(d[:-1]) + "." + d[-1]) if len(d[-1]) == 2 else t.replace(",", "")

    elif "." in t:

        d = t.split(".")

        if len(d[-1]) == 3: t = t.replace(".", "")

    try: return float(t)

    except Exception: return 0.0



def skini(url):

    req = urllib.request.Request(url, headers={

        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",

        "Accept-Language": "sr-RS,sr;q=0.9,en;q=0.8"

    })

    with urllib.request.urlopen(req, timeout=15) as r:

        return r.read().decode("utf-8", errors="ignore")



KATEGORIJE = [
    ("https://www.buzzsneakers.rs/SRB_rs/proizvodi?filters%5Bpromo%5D=1", "Buzz Sneakers", "#patike", 2),
    ("https://www.sportvision.rs/proizvodi?filters%5Bpromo%5D=1", "Sport Vision", "#patike", 2),
    ("https://www.planetasport.rs/akcija.html", "Planeta Sport", "#patike", 2),
    ("https://www.djaksport.com/akcija", "Djak Sport", "#patike", 2),
    ("https://shop.lilly.rs/akcije", "Lilly Drogerie", "#parfemi", 2),
    ("https://www.dm.rs/novo/promocije", "dm Drogerie", "#parfemi", 2),

    ("https://www.eponuda.com/mobilni-telefoni-cene", "ePonuda Telefoni", "#tehnika", 3),

    ("https://www.eponuda.com/televizori-cene", "ePonuda TV", "#tehnika", 3),

    ("https://www.eponuda.com/laptopovi-cene", "ePonuda Laptopovi", "#tehnika", 3),

    ("https://www.eponuda.com/tableti-cene", "ePonuda Tableti", "#tehnika", 2),

    ("https://www.eponuda.com/monitori-cene", "ePonuda Monitori", "#tehnika", 2),

    ("https://www.eponuda.com/ves-masine-cene", "ePonuda Ves Masine", "#tehnika", 2),

    ("https://www.eponuda.com/frizideri-cene", "ePonuda Frizideri", "#tehnika", 2),

    ("https://www.eponuda.com/sporeti-cene", "ePonuda Sporeti", "#tehnika", 2),

    ("https://www.eponuda.com/masine-za-pranje-sudova-cene", "ePonuda Sudomasine", "#tehnika", 2),

    ("https://www.eponuda.com/mikrotalasne-pecnice-cene", "ePonuda Mikrotalasne", "#tehnika", 2),

    ("https://www.eponuda.com/auto-gume-cene", "ePonuda Auto Gume", "#auto", 3),

    ("https://www.eponuda.com/akumulatori-cene", "ePonuda Akumulatori", "#auto", 2),

    ("https://www.eponuda.com/ratkapne-cene", "ePonuda Auto Oprema", "#auto", 2),

    ("https://www.eponuda.com/vitamini-i-minerali-cene", "ePonuda Vitamini", "#apoteka", 3),

    ("https://www.eponuda.com/kreme-za-lice-cene", "ePonuda Nega Lica", "#parfemi", 2),

    ("https://www.eponuda.com/zenski-parfemi-cene", "ePonuda Zenski Parfemi", "#parfemi", 3),

    ("https://www.eponuda.com/muski-parfemi-cene", "ePonuda Muski Parfemi", "#parfemi", 2),

    ("https://www.eponuda.com/kafa-cene", "ePonuda Market Kafa", "#market", 3),

    ("https://www.eponuda.com/cajevi-cene", "ePonuda Market Cajevi", "#market", 2),

    ("https://www.eponuda.com/pelene-cene", "ePonuda Bebe Pelene", "#bebe", 2),

    ("https://www.eponuda.com/hrana-za-bebe-cene", "ePonuda Bebe Hrana", "#bebe", 2),

    ("https://www.eponuda.com/namestaj-cene", "ePonuda Namestaj", "#kuca", 3),

    ("https://www.eponuda.com/patike-cene", "ePonuda Patike", "#patike", 3),

    ("https://www.eponuda.com/jakne-cene", "ePonuda Jakne", "#patike", 2),

    ("https://www.beo-car.rs/akcija", "Beo-Car Auto", "#auto", 3),

    ("https://www.lavauto.rs/akcije", "Lav Auto", "#auto", 2),

    ("https://www.apotekasrbotrade.rs/srpski/akcije", "Srbotrade Apoteka", "#apoteka", 2),

]



def pokreni_sve_cene(baza, pg=None):

    procitano_cena = 0

    sa_popustom = 0

    novih = 0

    for base_url, radnja, tag, str_max in KATEGORIJE:

        for p in range(1, str_max + 1):

            url = base_url if p == 1 else (f"{base_url}?page={p}" if "eponuda.com" not in base_url else f"{base_url}/{p}")

            try:

                if pg is not None:

                    pg.goto(url, timeout=15000, wait_until="domcontentloaded")

                    pg.wait_for_timeout(800)

                    html = pg.content()

                else:

                    html = skini(url)

                dom = "/".join(base_url.split("/")[:3])

                soup = BeautifulSoup(html, "html.parser")

                for box in soup.select("article, li, div[class*=product], div[class*=item], div[class*=card], div[class*=artikal], div[class*=b-item]"):

                    if box.find(["article", "li"]): continue

                    h_el = box.find(["h1", "h2", "h3", "h4"])

                    a = (h_el.find("a", href=True) if h_el else None) or box.find("a", href=True, title=True) or box.find("a", href=True)

                    if not a: continue

                    href = a["href"]

                    if not href.startswith("http"): href = dom + ("" if href.startswith("/") else "/") + href

                    if href.rstrip("/") in (dom.rstrip("/"), base_url.rstrip("/")) or len(href) < len(dom) + 12: continue

                    txt = " ".join(box.get_text(" ").split())

                    if len(txt) < 12 or len(txt) > 1200: continue

                    sve_m = re.findall(r"(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{2})?|\d{3,6}(?:[.,]\d{2})?)\s*(?:RSD|din|DIN|дин|,-)", txt)

                    if not sve_m: continue

                    cene = sorted(set(c for c in (ocisti_cenu(x) for x in sve_m) if 50 <= c <= 2500000))

                    if not cene: continue

                    procitano_cena += 1

                    nova_c = cene[0]

                    stara_c = cene[-1] if len(cene) > 1 and nova_c * 1.10 <= cene[-1] <= nova_c * 2.2 else nova_c

                    if stara_c > nova_c:

                        sa_popustom += 1

                    h = box.find(["h1", "h2", "h3", "h4"]) or a

                    naziv = re.sub(r"\d[\d.,\s]*(?:RSD|din|DIN|дин|,-).*", "", " ".join(h.get_text(" ").split())).strip()[:110]

                    if len(naziv) < 4: continue

                    img = box.find("img")

                    slika = ""

                    if img:

                        slika = img.get("data-src") or img.get("data-original") or img.get("src") or ""

                        if slika.startswith("/"): slika = dom + slika

                    if href not in baza:

                        novih += 1

                    else:

                        stara_iz_baze = float(baza[href].get("stara_cena", nova_c) or nova_c)

                        if stara_iz_baze > stara_c:

                            stara_c = stara_iz_baze

                    baza[href] = {"naziv": naziv, "cena": nova_c, "stara_cena": stara_c, "radnja": radnja, "tag": tag, "slika": slika}

            except Exception:

                pass

    print(f"SKENER IZVESTAJ -> Procitano cena: {procitano_cena} | Pravih akcija sa popustom: {sa_popustom} | Novih: {novih} | UKUPNO U BAZI: {len(baza)}")

    return baza
