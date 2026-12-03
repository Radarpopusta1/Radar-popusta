import subprocess, json, os, re, time, html

exec("\n".join(open("radar.py", encoding="utf-8").read().splitlines()[:180]))
BAZA = "dognet_poslato.json"
poslato = json.load(open(BAZA, encoding="utf-8")) if os.path.exists(BAZA) else []

FEEDS = [
    ("GymBeam", "https://mergado.com", 274),
    ("Shoppster", "https://channable.com", 4),
    ("Shoppster", "https://channable.com", 8),
    ("Shoppster", "https://channable.com", 3),
    ("Shoppster", "https://wakeupdata.com", 4),
    ("Emmezeta", "https://emmezeta.hr", 8),
    ("Autogume", "https://emina24.de", 276),
    ("Autogume", "https://emina24.de", 276),
    ("Tirendo", "https://emina24.de", 276),
]

def odredi_sobu(naslov, kat, def_soba):
    t = (naslov + " " + kat).lower()
    if any(w in t for w in ["guma", "pneumat", "felna", "auto ", "ulje za motor"]): return 276, "#auto"
    if any(w in t for w in ["patik", "trenerk", "dres", "nike", "adidas", "puma", "reebok"]): return 2, "#patike"
    if any(w in t for w in ["haljin", "jakn", "majic", "farmer", "cipele", "torb", "sat "]): return 3, "#moda"
    if any(w in t for w in ["parfem", "krema", "serum", "sampon", "smink", "maskara"]): return 271, "#parfemi"
    if any(w in t for w in ["protein", "kreatin", "vitamin", "omega", "magnezijum", "suplement"]): return 274, "#apoteke"
    if any(w in t for w in ["pelene", "kolica", "beb", "decij", "igrack", "lego"]): return 278, "#bebe"
    if any(w in t for w in ["televizor", "telefon", "laptop", "slusalic", "frizider", "ves masin", "usisivac", "klima"]): return 4, "#tehnika"
    if any(w in t for w in ["krevet", "ormar", "sto ", "stolic", "sofa", "dusek", "posteljin", "tiganj", "busilic"]): return 8, "#kuca"
    tags = {2:"#patike",3:"#moda",4:"#tehnika",5:"#marketi",8:"#kuca",271:"#parfemi",274:"#apoteke",276:"#auto",278:"#bebe",280:"#igracke"}
    return def_soba, tags.get(def_soba, "#akcija")

def parsiraj_cenu(s):
    if not s: return 0.0
    nums = re.findall(r"[0-9]+[.,]?[0-9]*", s.replace(" ", ""))
    if not nums: return 0.0
    v = nums[0]
    if "," in v and "." in v: v = v.replace(".", "").replace(",", ".")
    elif "," in v: v = v.replace(",", ".")
    try: return float(v)
    except: return 0.0

def izvuci_tag(blok, imena):
    for ime in imena:
        m = re.search(rf"<(?:[a-zA-Z0-9_]+:)?{ime}\b[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</(?:[a-zA-Z0-9_]+:)?{ime}>", blok, re.I | re.S)
        if m and m.group(1).strip():
            return html.unescape(m.group(1).strip())
        m2 = re.search(rf"<(?:[a-zA-Z0-9_]+:)?{ime}\b[^>]*href=[\"']([^\"']+)[\"']", blok, re.I)
        if m2 and m2.group(1).strip():
            return html.unescape(m2.group(1).strip())
    return ""

def pokreni():
    ukupno = 0
    for radnja, url, def_soba in FEEDS:
        try:
            time.sleep(8)
            tekst = subprocess.check_output(["curl", "-s", "-L", "--max-time", "40", "-H", "Accept: application/xml,text/xml,*/*", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", url]).decode("utf-8", errors="ignore")
            blokovi = re.findall(r"<(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)\b[^>]*>.*?</(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)>", tekst, re.I | re.S)
            print(radnja, "ucitano artikala:", len(blokovi), "| pocetak:", repr(tekst[:60]))
            kandidati = []
            for b in blokovi:
                naslov = izvuci_tag(b, ["title", "productname", "name"])
                link = izvuci_tag(b, ["link", "url"])
                slika = izvuci_tag(b, ["image_link", "imgurl", "image"])
                kat = izvuci_tag(b, ["product_type", "google_product_category", "categorytext"])
                stara = parsiraj_cenu(izvuci_tag(b, ["price", "old_price", "regular_price", "price_before_discount"]))
                nova = parsiraj_cenu(izvuci_tag(b, ["sale_price", "price_vat", "discount_price", "special_price"]))
                if not nova: nova = stara; stara = 0
                if naslov and link and stara > nova > 100 and stara <= nova * 3.5:
                    pop = round((1 - nova / stara) * 100)
                    if 15 <= pop <= 80:
                        kljuc = f"{radnja}:{naslov[:45]}:{int(nova)}"
                        if kljuc not in poslato:
                            kandidati.append((pop, naslov[:90], stara, nova, link, slika, kat, kljuc))
            kandidati.sort(reverse=True)
            for pop, naslov, stara, nova, link, slika, kat, kljuc in kandidati[:1]:
                soba, tag = odredi_sobu(naslov, kat, def_soba)
                msg = f"🔥 <b>{radnja.upper()} AKCIJA -{pop}%</b>\n\n📦 <b>{naslov}</b>\n❌ Stara cena: {stara:,.2f} RSD\n✅ Nova cena: <b>{nova:,.2f} RSD</b>\n👉 <a href=\"{link}\">POGLEDAJ PONUDU</a>\n{tag}"
                posalji_telegram(msg, slika_url=slika, soba_id=soba)
                poslato.append(kljuc)
                ukupno += 1
        except Exception as e:
            print(radnja, "info:", e)
    json.dump(poslato[-1500:], open(BAZA, "w", encoding="utf-8"), ensure_ascii=False)
    print("DOGNET XML POSLATO:", ukupno)

if __name__ == "__main__":
    pokreni()
