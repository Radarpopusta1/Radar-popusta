import json, os, re, html
from playwright.sync_api import sync_playwright

exec("\n".join(open("radar.py", encoding="utf-8").read().splitlines()[:180]))
BAZA = "dognet_poslato.json"
poslato = json.load(open(BAZA, encoding="utf-8")) if os.path.exists(BAZA) else []

FEEDS = [
    ("GymBeam", "https://mergado.com", 274),
    ("Shoppster", "https://channable.com", 4),
    ("Shoppster", "https://channable.com", 8),
    ("Shoppster", "https://channable.com", 3),
    ("Shoppster", "https://wakeupdata.com", 4),
    ("Emmezeta", "https://s3.emmezeta.hr/feeds/kika_smind.xml", 8),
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
    if any(w in t for w in ["televizor", "telefon", "laptop", "slusalic", "frizider", "ves masin", "usisivac", "klima", "soundbar", "espresso", "pegla", "mikser", "blender", "toster", "rerna", "sudomasin"]): return 4, "#tehnika"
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        ctx = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        page = ctx.new_page()
        for radnja, url, def_soba in FEEDS:
            try:
                page.wait_for_timeout(4000)
                resp = ctx.request.get(url, timeout=45000)
                tekst = resp.text()
                blokovi = re.findall(r"<(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)[\s>].*?</(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)>", tekst, re.I | re.S)
                print(radnja, "ucitano artikala:", len(blokovi), "|", repr(tekst[:50]))
                kandidati = []
                for b in blokovi:
                    naslov = izvuci_tag(b, ["title", "productname", "name"])
                    link = izvuci_tag(b, ["link", "url"])
                    slika = izvuci_tag(b, ["image_link", "mainImage", "imgurl", "image"])
                    kat = izvuci_tag(b, ["product_type", "fileUnder", "google_product_category", "categorytext"])
                    reg = parsiraj_cenu(izvuci_tag(b, ["regularPrice", "regular_price", "old_price", "price_before_discount"]))
                    pr = parsiraj_cenu(izvuci_tag(b, ["price"]))
                    sale = parsiraj_cenu(izvuci_tag(b, ["sale_price", "clubPrice", "price_vat", "discount_price", "special_price"]))
                    if reg > pr > 0:
                        stara, nova = reg, pr
                    elif pr > sale > 0:
                        stara, nova = pr, sale
                    else:
                        stara, nova = 0, pr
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
        browser.close()
    json.dump(poslato[-1500:], open(BAZA, "w", encoding="utf-8"), ensure_ascii=False)
    print("DOGNET XML POSLATO:", ukupno)

if __name__ == "__main__":
    pokreni()
