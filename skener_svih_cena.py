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
    ("https://www.eponuda.com/ves-masine-cene", "ePonuda Ves Masine", "#tehnika"),
    ("https://www.eponuda.com/frizideri-cene", "ePonuda Frizideri", "#tehnika"),
    ("https://www.eponuda.com/klima-uredjaji-cene", "ePonuda Klime", "#tehnika"),
    ("https://www.eponuda.com/usisivaci-cene", "ePonuda Usisivaci", "#tehnika"),
    ("https://www.eponuda.com/aparati-za-kafu-cene", "ePonuda Aparati za kafu", "#tehnika"),
    ("https://www.eponuda.com/pametni-satovi-cene", "ePonuda Satovi", "#tehnika"),
    ("https://www.eponuda.com/slusalice-cene", "ePonuda Slusalice", "#tehnika"),
    ("https://www.eponuda.com/auto-gume-cene", "ePonuda Auto Gume", "#auto"),
    ("https://www.eponuda.com/akumulatori-cene", "ePonuda Akumulatori", "#auto"),
    ("https://www.eponuda.com/auto-delovi-cene", "ePonuda Auto Delovi", "#auto"),
    ("https://www.eponuda.com/auto-kozmetika-cene", "ePonuda Auto Kozmetika", "#auto"),
    ("https://www.eponuda.com/vitamini-i-minerali-cene", "ePonuda Vitamini", "#apoteka"),
    ("https://www.eponuda.com/dijetetski-suplementi-cene", "ePonuda Suplementi", "#apoteka"),
    ("https://www.eponuda.com/nega-lica-cene", "ePonuda Nega Lica", "#parfemi"),
    ("https://www.eponuda.com/parfemi-cene", "ePonuda Parfemi", "#parfemi"),
    ("https://www.eponuda.com/kafa-cene", "ePonuda Market Kafa", "#market"),
    ("https://www.eponuda.com/cokolade-cene", "ePonuda Market Cokolade", "#market"),
    ("https://www.eponuda.com/deterdzenti-za-ves-cene", "ePonuda Market Hemija", "#market"),
    ("https://www.eponuda.com/hrana-za-pse-cene", "ePonuda Kucni Ljubimci", "#market"),
    ("https://www.eponuda.com/pelene-cene", "ePonuda Bebe Pelene", "#bebe"),
    ("https://www.eponuda.com/kolica-za-bebe-cene", "ePonuda Bebe Kolica", "#bebe"),
    ("https://www.eponuda.com/namestaj-cene", "ePonuda Namestaj", "#kuca"),
    ("https://www.eponuda.com/duseci-cene", "ePonuda Duseci", "#kuca"),
    ("https://www.eponuda.com/busilice-cene", "ePonuda Alati Busilice", "#kuca"),
    ("https://www.eponuda.com/brusilice-cene", "ePonuda Alati Brusilice", "#kuca"),
    ("https://www.eponuda.com/kosilice-cene", "ePonuda Basta Kosilice", "#kuca"),
    ("https://www.eponuda.com/patike-cene", "ePonuda Patike", "#patike"),
    ("https://www.eponuda.com/bicikli-cene", "ePonuda Sport Bicikli", "#patike"),
    ("https://www.jakovsistem.com/akcije", "Jakov Sistem Tehnika", "#tehnika"),
    ("https://www.beo-car.rs/akcija", "Beo-Car Auto", "#auto"),
]

def pokreni_sve_cene(baza):
    novih = 0
    for url, radnja, tag in KATEGORIJE:
        try:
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
