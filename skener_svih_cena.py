import subprocess, sys
try: import bs4
except ImportError: subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "beautifulsoup4"])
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
    ("https://www.eponuda.com/mobilni-telefoni-cene", "ePonuda Telefoni", "#tehnika"),
    ("https://www.eponuda.com/televizori-cene", "ePonuda TV", "#tehnika"),
    ("https://www.eponuda.com/laptopovi-cene", "ePonuda Laptopovi", "#tehnika"),
    ("https://www.eponuda.com/tableti-cene", "ePonuda Tableti", "#tehnika"),
    ("https://www.eponuda.com/monitori-cene", "ePonuda Monitori", "#tehnika"),
    ("https://www.eponuda.com/ves-masine-cene", "ePonuda Ves Masine", "#tehnika"),
    ("https://www.eponuda.com/frizideri-cene", "ePonuda Frizideri", "#tehnika"),
    ("https://www.eponuda.com/sporeti-cene", "ePonuda Sporeti", "#tehnika"),
    ("https://www.eponuda.com/masine-za-pranje-sudova-cene", "ePonuda Sudomasine", "#tehnika"),
    ("https://www.eponuda.com/mikrotalasne-pecnice-cene", "ePonuda Mikrotalasne", "#tehnika"),
    ("https://www.eponuda.com/auto-gume-cene", "ePonuda Auto Gume", "#auto"),
    ("https://www.eponuda.com/akumulatori-cene", "ePonuda Akumulatori", "#auto"),
    ("https://www.eponuda.com/ratkapne-cene", "ePonuda Auto Oprema", "#auto"),
    ("https://www.eponuda.com/vitamini-i-minerali-cene", "ePonuda Vitamini", "#apoteka"),
    ("https://www.eponuda.com/kreme-za-lice-cene", "ePonuda Nega Lica", "#parfemi"),
    ("https://www.eponuda.com/zenski-parfemi-cene", "ePonuda Zenski Parfemi", "#parfemi"),
    ("https://www.eponuda.com/muski-parfemi-cene", "ePonuda Muski Parfemi", "#parfemi"),
    ("https://www.eponuda.com/kafa-cene", "ePonuda Market Kafa", "#market"),
    ("https://www.eponuda.com/cajevi-cene", "ePonuda Market Cajevi", "#market"),
    ("https://www.eponuda.com/pelene-cene", "ePonuda Bebe Pelene", "#bebe"),
    ("https://www.eponuda.com/hrana-za-bebe-cene", "ePonuda Bebe Hrana", "#bebe"),
    ("https://www.eponuda.com/namestaj-cene", "ePonuda Namestaj", "#kuca"),
    ("https://www.eponuda.com/foteljepolice-i-regali-cene", "ePonuda Regali", "#kuca"),
    ("https://www.eponuda.com/patike-cene", "ePonuda Patike", "#patike"),
    ("https://www.eponuda.com/jakne-cene", "ePonuda Jakne", "#patike"),
    ("https://www.jakovsistem.com/akcije", "Jakov Sistem Tehnika", "#tehnika"),
    ("https://www.beo-car.rs/akcija", "Beo-Car Auto", "#auto"),
]

def pokreni_sve_cene(baza, pg=None):
    novih = 0
    for url, radnja, tag in KATEGORIJE:
        try:
            if pg is not None:
                pg.goto(url, timeout=15000, wait_until="domcontentloaded")
                pg.wait_for_timeout(1000)
                html = pg.content()
            else:
                html = skini(url)
            dom = "/".join(url.split("/")[:3])
            soup = BeautifulSoup(html, "html.parser")
            for box in soup.select("article, li, div[class*=product], div[class*=item], div[class*=card], div[class*=artikal], div[class*=b-item]"):
                a = box.find("a", href=True)
                if not a: continue
                href = a["href"]
                if not href.startswith("http"): href = dom + ("" if href.startswith("/") else "/") + href
                if len(href) < len(dom) + 6: continue
                txt = " ".join(box.get_text(" ").split())
                if len(txt) < 12 or len(txt) > 1200: continue
                m = re.search(r"(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{2})?|\d{3,6}(?:[.,]\d{2})?)\s*(?:RSD|din|DIN|дин|,-)", txt)
                if not m: continue
                c = ocisti_cenu(m.group(1))
                if not (50 <= c <= 2500000): continue
                h = box.find(["h1", "h2", "h3", "h4"]) or a
                naziv = re.sub(r"\d[\d.,\s]*(?:RSD|din|DIN|дин|,-).*", "", " ".join(h.get_text(" ").split())).strip()[:110]
                if len(naziv) < 4: continue
                img = box.find("img")
                slika = ""
                if img:
                    slika = img.get("data-src") or img.get("data-original") or img.get("src") or ""
                    if slika.startswith("/"): slika = dom + slika
                if href not in baza:
                    baza[href] = {"naziv": naziv, "cena": c, "stara_cena": c, "radnja": radnja, "tag": tag, "slika": slika}
                    novih += 1
        except Exception:
            pass
    print(f"SKENER SVIH CENA UPISAO NOVIH: {novih} | UKUPNO U BAZI: {len(baza)}")
    return baza
