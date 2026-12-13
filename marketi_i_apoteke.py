import os
TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", os.environ.get("CHAT_ID", ""))
BRENDOVI = ("nike","air max","air force","jordan","adidas","ultraboost","samba","gazelle","new balance","skechers","puma","reebok","asics","salomon","under armour","converse","vans","hoka","bosch","makita","dewalt","einhell","black+decker","metabo","karcher","parkside","chicco","cybex","maxi cosi","peg perego","kinderkraft","inglesina","avent","pampers","lego","playmobil","hot wheels","barbie","samsung","lg ","sony","philips","xiaomi","apple","iphone","lenovo","hp ","asus","acer","jbl","playstation","ps5","nintendo","dyson","delonghi","tefal","rowenta","gorenje","beko","dior","chanel","versace","hugo boss","armani","calvin klein","paco rabanne","carolina herrera","ysl","lancome","tom ford","jean paul gaultier","la roche","bioderma","eucerin","cerave","vichy","uriage","avene","optimum","dymatize","scitec","biotech","michelin","continental","goodyear","bridgestone","pirelli","tommy hilfiger","calvin klein","guess","lacoste","levis","diesel","replay","armani","boss","timberland","geox","superdry","karl lagerfeld","michael kors","furla","fossil","casio","tissot","sonax","turtle wax","liqui moly","motul","castrol","varta","exide","dunlop","hankook","sava","tigar","samsonite","american tourister","tommy hilfiger","guess","levis","lacoste","diesel","replay","napapijri","the north face","columbia","jack wolfskin","helly hansen","superdry","gant","ralph lauren","timberland","pepe jeans","boss","emporio armani","liu jo","karl lagerfeld","zara","mango","reserved","sinsay","mohito","h&m","legend","mona")
SR_HITOVI = ('patike', 'trenerka', 'busilica', 'bušilica', 'brusilica', 'srafilica', 'šrafilica', 'testera', 'kompresor', 'set alata', 'gedore', 'aku busilica', 'aku bušilica', 'udarna busilica', 'udarna bušilica', 'hilti', 'cirkular', 'ubodna testera', 'motorna testera', 'aparat za varenje', 'inverter', 'perac pod pritiskom', 'perač pod pritiskom', 'hidropak', 'pumpa za vodu', 'agregat', 'kosilica', 'kosačica', 'trimer', 'duvac lisca', 'duvač lišća', 'prskalica', 'merdevine', 'laserski nivelir', 'glodalica', 'blanja', 'polirka', 'cekic', 'čekić', 'kljuc', 'ključ', 'klesta', 'klešta', 'srafciger', 'šrafciger', 'baterija 18v', 'kofer za alat', 'kolica', 'auto sedi', 'krevetac', 'hranilica', 'pelene', 'trotinet', 'lego', 'tricikl', 'guralica', 'monitor za bebe', 'sterilizator', 'pumpica za izmlazanje', 'televizor', 'smart tv', 'air fryer', 'friteza', 'usisiva', 'aparat za kafu', 'espresso', 'pametni sat', 'smartwatch', 'slusalic', 'slušalic', 'laptop', 'playstation', 'ps5', 'monitor', 'tastatura', 'projektor', 'soundbar', 'zvucnik', 'zvučnik', 'pegla', 'parna stanica', 'masina za ves', 'mašina za veš', 'masina za sudove', 'frizider', 'frižider', 'klima', 'grejalica', 'konvektor', 'radijator', 'preciscivac vazduha', 'prečišćivač vazduha', 'mikrotalasna', 'blender', 'mikser', 'parfem', 'eau de parfum', 'whey', 'protein', 'kreatin', 'kolagen', 'omega', 'magnezijum', 'tlakomer', 'inhalator', 'elektricna cetkica', 'garnitura', 'krevet', 'dusek', 'dušek', 'ormar', 'komoda', 'fotelja', 'trpezarij', 'tepih', 'posteljina', 'zimske gume', 'letnje gume', 'all season', 'sve sezone', 'skije', 'pancerice', 'ski jakna', 'ski pantalone', 'ski oprema', 'sobni bicikl', 'traka za trcanje', 'tegovi', 'bucice', 'bućice', 'kofer', 'zimska jakna', 'perjana jakna', 'ranac', 'torba', 'akumulator', 'motorno ulje', 'auto kozmetika', 'patosnice', 'brisaci', 'punjac akumulatora', 'krovni kofer', 'lanci za sneg', 'kamera za auto', 'kaput', 'dukserica', 'farmerke', 'haljina', 'prsluk')

import random

def proveri_eponuda_cenu(naslov, nasa_cena, min_prag=2000):
    if nasa_cena < min_prag:
        return True, ""
    try:
        import urllib.request, urllib.parse, re
        reci = [w for w in re.sub(r"[^a-zA-Z0-9šđčćžŠĐČĆŽ\s-]", " ", naslov).split() if len(w) >= 2][:5]
        if len(reci) < 2:
            return True, ""
        q = urllib.parse.quote(" ".join(reci))
        req = urllib.request.Request(f"https://eponuda.com/pretraga?q={q}", headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=4).read().decode("utf-8", errors="ignore")
        cene = []
        for m in re.findall(r"(\d{1,3}(?:\.\d{3})+)\s*(?:rsd|din)", html, re.I):
            val = float(m.replace(".", ""))
            if nasa_cena * 0.45 <= val <= nasa_cena * 2.2:
                cene.append(val)
        if cene:
            najmanja = min(cene)
            if najmanja < nasa_cena * 0.96:
                print(f"BLOKIRANO (ePonuda ima jeftinije {najmanja:.0f} vs {nasa_cena:.0f}): {naslov[:45]}", flush=True)
                return False, ""
            if nasa_cena <= najmanja:
                return True, "<b>✅ PROVERENO NAJNIŽA CENA</b>\n"
    except Exception:
        pass
    return True, ""

import subprocess, gzip, json, os, re, html

exec(open("radar.py", encoding="utf-8").read().split("\ndef ")[0])
import urllib.request, urllib.parse
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "@radarpopusta")
def posalji_tg(tekst, soba=None, link=None, slika=None, **kwargs):
    try:
        import radar as _rad_m
        _rad_m.posalji_telegram(tekst, soba_id=soba, link=link, slika=slika)
        return
    except Exception:
        pass
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": tekst, "parse_mode": "HTML", "disable_web_page_preview": True, **({"message_thread_id": soba} if soba else {})}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, timeout=15)

BAZA = "dognet_poslato.json"
_pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
poslato = set(_pc.get("_xml_poslato", []))

def odredi_sobu(naslov, kat="", def_soba=None):
    _nl = (naslov + " " + kat).lower()
    if any(w in _nl for w in ("bosch", "makita", "dewalt", "einhell", "metabo", "parkside", "i-boxx", "l-boxx", "gedore", "alata", "brusilic", "busilic", "bušilic", "srafilic", "šrafilic")):
        return 1188, "#alati" 
    t = (naslov + " " + kat).lower()
    if any(w in t for w in ["garnitura", "krevet", "dušek", "dusek", "ormar", "komoda", "fotelja", "trpezarij", "stolica", "tepih", "zavesa", "posteljina", "lampa", "luster", "bušilica", "busilica", "brusilica", "usisivač", "usisivac", "nameštaj", "namestaj", "kuhinj", "kupatil"]):
        return 250, "#kuca"
    return odredi_sobu_orig(naslov, kat, def_soba)

def odredi_sobu_orig(naslov, kat, def_soba):
    t = (naslov + " " + kat).lower()
    if any(w in t for w in ["patik", "trenerk", "dres", "nike", "adidas", "puma", "reebok", "sport"]): return 2, "#patike"
    if any(w in t for w in ["haljin", "jakn", "majic", "dzemper", "džemper", "duks", "farmer", "pantalone", "cipele", "torb", "sat ", "kosulj", "košulj", "odeca", "odeća", "prsluk", "kaput", "sako", "suknja", "komplet", "naočare", "naocare", "novčanik", "novcanik", "kaiš", "kais", "čizme", "cizme", "sandale"]): return 9, "#moda"
    if any(w in t for w in ["parfem", "krema", "serum", "sampon", "šampon", "smink", "šmink", "maskara", "kozmetik"]): return 3, "#parfemi"
    if any(w in t for w in ["protein", "kreatin", "vitamin", "omega", "magnezijum", "suplement", "apotek", "zdravlj"]): return 274, "#apoteke"
    if any(w in t for w in ["pelene", "kolica", "beb", "decij", "dečij", "igrack", "igračk", "lego"]): return (7, "#igracke") if any(k in t for k in ("igračk", "igrack", "lego", "lutka", "slagalic")) else (4, "#bebe")
    if any(w in t for w in ["televizor", "telefon", "laptop", "slusalic", "slušalic", "frizider", "frižider", "ves masin", "veš mašin", "usisivac", "usisivač", "klima", "espresso", "pegla", "mikser", "blender", "monitor"]): return 6, "#tehnika"
    if any(w in t for w in ["krevet", "ormar", "sto ", "stolic", "sofa", "dusek", "dušek", "posteljin", "tiganj", "busilic", "bušilic", "namestaj", "nameštaj"]): return 250, "#kuca"
    tags = {271:"#auto",9:"#moda",3:"#parfemi",274:"#apoteke",4:"#bebe",6:"#tehnika",2:"#patike",250:"#kuca"}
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
    for naslov in imena:
        m = re.search(rf"<(?:[a-zA-Z0-9_]+:)?{naslov}\b[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</(?:[a-zA-Z0-9_]+:)?{naslov}>", blok, re.I | re.S)
        if m and m.group(1).strip():
            return html.unescape(m.group(1).strip())
    return ""

def pokreni():
    ukupno = 0
    for linija in open("feed_urlovi.txt", encoding="utf-8"):
        linija = linija.strip()
        if not linija or "|" not in linija: continue
        delovi_f=linija.split("|"); radnja,url=delovi_f[0].strip(),delovi_f[1].strip(); def_soba=int(delovi_f[2].strip()) if len(delovi_f)>2 else 6
        def_soba = int(def_soba)
        try:
            tmp = "feed_trenutni.xml"
            if os.path.exists(tmp): os.remove(tmp)
            subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36", "-H", "Accept: application/xml,text/xml,*/*", "-o", tmp, url], check=True)
            raw = open(tmp, "rb").read()
            if raw[:2] == b"\x1f\x8b": raw = gzip.decompress(raw)
            tekst = raw.decode("utf-8", errors="ignore")
            blokovi = re.findall(r"<(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)\b[^>]*>.*?</(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)>", tekst, re.I | re.S)
            print(radnja, "ucitano artikala:", len(blokovi))
            kandidati = []; ukupno_radnja = 0
            for b in blokovi:
                naslov = izvuci_tag(b, ["title", "productname", "name"])
                link = izvuci_tag(b, ["link", "url"])
                slika = izvuci_tag(b, ["image_link", "mainImage", "imgurl", "image"])
                kat = izvuci_tag(b, ["product_type", "fileUnder", "google_product_category", "categorytext"])
                reg = parsiraj_cenu(izvuci_tag(b, ["regularPrice", "regular_price", "old_price", "price_before_discount"]))
                pr = parsiraj_cenu(izvuci_tag(b, ["price"]))
                sale = parsiraj_cenu(izvuci_tag(b, ["sale_price", "clubPrice", "price_vat", "discount_price", "special_price"]))
                if reg > pr > 0: stara, nova = reg, pr
                elif pr > sale > 0: stara, nova = pr, sale
                else: stara, nova = 0, pr
                if naslov and link and stara == 0 and 4500 <= nova <= 12500 and any(dim in naslov.lower() for dim in ["r15", "r16", "r17", "r18"]) and any(br in naslov.lower() for br in ["michelin", "continental", "pirelli", "dunlop", "goodyear", "kleber", "hankook", "firestone", "uniroyal", "nokian", "semperit", "sava", "tigar", "barum", "fulda", "bridgestone"]):
                    kljuc = f"{radnja}:{naslov[:45]}:{int(nova)}"
                    if kljuc not in poslato:
                        kandidati.append((36, naslov[:90], 0, nova, link, slika, kat, kljuc))
                elif naslov and link and stara > nova > 100 and stara <= nova * 3.5:
                    pop = round((1 - nova / stara) * 100)
                    if (35 <= pop <= 80) or (20 <= pop <= 80 and stara >= 12000 and (stara - nova) >= 5000):
                        kljuc = f"{radnja}:{naslov[:45]}:{int(nova)}"
                        if kljuc not in poslato:
                            kandidati.append((pop, naslov[:90], stara, nova, link, slika, kat, kljuc))
            kandidati.sort(reverse=True)
            try:
                zelje = json.load(open("zelje.json", encoding="utf-8")) if os.path.exists("zelje.json") else {}
                if zelje and isinstance(zelje, dict):
                    z_promena = False
                    for _zk, pod in zelje.items():
                        if not isinstance(pod, dict): continue
                        tr = pod.get("tr") or (_zk.split("_", 1)[-1] if "_" in _zk else _zk)
                        reci = [w for w in tr.strip().lower().replace("/", " ").split() if len(w) >= 2]
                        if not reci: continue
                        vec_p = set(pod.get("poslato", []))
                        ut = "@" + pod["user"] if pod.get("user") and not str(pod["user"]).startswith("@") else str(pod.get("user", "Kupac"))
                        th = int(pod.get("thread", 242))
                        for _pop, _naslov, _stara, _nova, _link, _slika, _soba, _kljuc in kandidati:
                            _nl = _naslov.lower().replace("/", " ")
                            if all(w in _nl for w in reci) and _link not in vec_p:
                                _ust_z = _stara - _nova
                                z_msg = f"🎯 <b>PRONAĐENO U BAZI ZA {ut}!</b> (traženo: <i>{tr}</i>)\n\n📦 <b>{_naslov}</b>\n❌ Stara cena: <s>{_stara:,.0f} RSD</s>\n✅ Akcijska cena: <b>{_nova:,.0f} RSD</b> (-{_pop:.0f}%)\n💰 Ušteda: <b>{_ust_z:,.0f} RSD</b>\n👉 <a href=\"{_link}\">POGLEDAJ ODMAH</a>"
                                posalji_tg(z_msg, th, slika=_slika, link=_link)
                                pod.setdefault("poslato", []).append(_link)
                                vec_p.add(_link)
                                z_promena = True
                                break
                    if z_promena:
                        json.dump(zelje, open("zelje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            except Exception as e:
                print("Zelje XML greska:", e, flush=True)
            PRAGOVI = {6:(2000,20,15), 2:(2000,28,15), 9:(1500,28,15), 3:(800,25,15), 750:(800,25,15), 250:(1500,22,15), 4:(1000,20,15), 7:(800,25,15), 1188:(1500,20,15), 274:(600,20,15), 271:(1200,15,15), 5:(150,20,15), 8:(1500,15,15)}
            BRENDOVI = ("nike","air max","air force","jordan","adidas","ultraboost","samba","gazelle","new balance","skechers","puma","reebok","asics","salomon","under armour","converse","vans","hoka","bosch","makita","dewalt","einhell","black+decker","metabo","karcher","parkside","chicco","cybex","maxi cosi","peg perego","kinderkraft","inglesina","avent","pampers","lego","playmobil","hot wheels","barbie","samsung","lg ","sony","philips","xiaomi","apple","iphone","lenovo","hp ","asus","acer","jbl","playstation","ps5","nintendo","dyson","delonghi","tefal","rowenta","gorenje","beko","dior","chanel","versace","hugo boss","armani","calvin klein","paco rabanne","carolina herrera","ysl","lancome","tom ford","jean paul gaultier","la roche","bioderma","eucerin","cerave","vichy","uriage","avene","optimum","dymatize","scitec","biotech","michelin","continental","goodyear","bridgestone","pirelli","sonax","turtle wax","liqui moly","motul","castrol","varta","exide","dunlop","hankook","sava","tigar","samsonite","american tourister","tommy hilfiger","guess","levis","lacoste","diesel","replay","napapijri","the north face","columbia","jack wolfskin","helly hansen","superdry","gant","ralph lauren","timberland","pepe jeans","boss","emporio armani","liu jo","karl lagerfeld","zara","mango","reserved","sinsay","mohito","h&m","legend","mona")
            SR_HITOVI = ('patike', 'trenerka', 'busilica', 'bušilica', 'brusilica', 'srafilica', 'šrafilica', 'testera', 'kompresor', 'set alata', 'gedore', 'aku busilica', 'aku bušilica', 'udarna busilica', 'udarna bušilica', 'hilti', 'cirkular', 'ubodna testera', 'motorna testera', 'aparat za varenje', 'inverter', 'perac pod pritiskom', 'perač pod pritiskom', 'hidropak', 'pumpa za vodu', 'agregat', 'kosilica', 'kosačica', 'trimer', 'duvac lisca', 'duvač lišća', 'prskalica', 'merdevine', 'laserski nivelir', 'glodalica', 'blanja', 'polirka', 'cekic', 'čekić', 'kljuc', 'ključ', 'klesta', 'klešta', 'srafciger', 'šrafciger', 'baterija 18v', 'kofer za alat', 'kolica', 'auto sedi', 'krevetac', 'hranilica', 'pelene', 'trotinet', 'lego', 'tricikl', 'guralica', 'monitor za bebe', 'sterilizator', 'pumpica za izmlazanje', 'televizor', 'smart tv', 'air fryer', 'friteza', 'usisiva', 'aparat za kafu', 'espresso', 'pametni sat', 'smartwatch', 'slusalic', 'slušalic', 'laptop', 'playstation', 'ps5', 'monitor', 'tastatura', 'projektor', 'soundbar', 'zvucnik', 'zvučnik', 'pegla', 'parna stanica', 'masina za ves', 'mašina za veš', 'masina za sudove', 'frizider', 'frižider', 'klima', 'grejalica', 'konvektor', 'radijator', 'preciscivac vazduha', 'prečišćivač vazduha', 'mikrotalasna', 'blender', 'mikser', 'parfem', 'eau de parfum', 'whey', 'protein', 'kreatin', 'kolagen', 'omega', 'magnezijum', 'tlakomer', 'inhalator', 'elektricna cetkica', 'garnitura', 'krevet', 'dusek', 'dušek', 'ormar', 'komoda', 'fotelja', 'trpezarij', 'tepih', 'posteljina', 'zimske gume', 'letnje gume', 'all season', 'sve sezone', 'skije', 'pancerice', 'ski jakna', 'ski pantalone', 'ski oprema', 'sobni bicikl', 'traka za trcanje', 'tegovi', 'bucice', 'bućice', 'kofer', 'zimska jakna', 'perjana jakna', 'ranac', 'torba', 'akumulator', 'motorno ulje', 'auto kozmetika', 'patosnice', 'brisaci', 'punjac akumulatora', 'krovni kofer', 'lanci za sneg', 'kamera za auto', 'kaput', 'dukserica', 'farmerke', 'haljina', 'prsluk')
            def deal_score(x):
                pop, naslov, stara, nova, link, slika, soba, kljuc = x
                nl = naslov.lower()
                s = random.uniform(0, 12)
                if any(a in link.lower() for a in ("shoppster", "gymbeam", "autogume", "tirendo")): s += 45
                if any(b in nl for b in BRENDOVI): s += 40
                if any(h in nl for h in SR_HITOVI): s += 35
                if 2500 <= nova <= 45000: s += 25
                elif nova > 45000: s += 15
                if soba in (274, 3, 4, 1188, 271, 6, 250, 2): s += 20
                elif soba == 9 and 'shoppster' in link.lower(): s += 35
                if (stara - nova) >= 3000: s += 15
                s += (100 + int(pop)) if (pop >= 45 or (stara - nova) >= 10000) else ((50 + int(pop)) if (pop >= 35 or (stara - nova) >= 5000) else int(pop))
                return s
            kandidati.sort(key=deal_score, reverse=True)
            _po_sobi = {}
            _po_prod_sobi = set()
            _po_prod_ukupno = {}
            _izabrani = []
            _izabrani_kljucevi = set()
            for _prolaz in (1, 2):
                for _x in kandidati:
                    _pop, _nova, _link, _soba, _kljuc = _x[0], _x[3], _x[4], odredi_sobu(_x[1], _x[6], def_soba)[0], _x[7]
                    if _kljuc in _izabrani_kljucevi: continue
                    if _soba in (9, 2) and _pop > 72: continue
                    _dom = _link.split("/")[2].replace("www.", "") if "//" in _link else "shop"
                    _is_aff = any(a in (_dom + " " + str(_x[1])).lower() for a in ("shoppster", "gymbeam", "autogume", "tirendo", "dognet", "tpo.lu"))
                    if _po_prod_ukupno.get(_dom, 0) >= (4 if _is_aff else 2): continue
                    if (not _is_aff or _soba == 271) and (_soba, _dom) in _po_sobi: continue
                    _min_c, _min_p, _max_k = PRAGOVI.get(_soba, (1500, 25, 2))
                    if _nova >= _min_c and _pop >= _min_p and _po_sobi.get(_soba, 0) < _max_k:
                        _izabrani.append(_x)
                        _izabrani_kljucevi.add(_kljuc)
                        _po_sobi[_soba] = _po_sobi.get(_soba, 0) + 1
                        _po_prod_sobi.add((_soba, _dom))
                        _po_prod_ukupno[_dom] = _po_prod_ukupno.get(_dom, 0) + 1
            for pop, naslov, stara, nova, link, slika, kat, kljuc in _izabrani:
                soba, tag = odredi_sobu(naslov, kat, def_soba)
                _je_guma_r = False
                if soba == 271 and any(r in naslov.lower() for r in ("r15", "r16", "r17", "r18")) and 4500 <= nova <= 16500:
                    if soba in (8, 271):
                        ok_ep, ep_min = True, 0
                        _ok_g_ep = True
                    else:
                        _ok_g_ep, _ = proveri_eponuda_cenu(naslov, nova)
                    _je_guma_r = _ok_g_ep
                    if not _je_guma_r and not _rad_m._proveri_naucni_prag(soba, naslov, stara, nova): continue
                    if soba in (2, 6, 9, 250, 1188):
                        _ok_ep, _ = proveri_eponuda_cenu(naslov, nova)
                        if not _ok_ep: continue
                    cena_txt = f"❌ Stara cena: {stara:,.2f} RSD\n✅ Nova cena: <b>{nova:,.2f} RSD</b>" if stara > 0 else f"✅ Super cena: <b>{nova:,.2f} RSD</b>"
                    naslov_pop = f"-{pop}%" if stara > 0 else "TOP CENA"
                    msg = f"🔥 <b>{radnja.upper()} AKCIJA {naslov_pop}</b>\n\n📦 <b>{naslov}</b>\n{cena_txt}\n👉 <a href=\"{link}\">POGLEDAJ PONUDU</a>\n{tag}"
                    import datetime as _dt
                    _h_sr = (_dt.datetime.utcnow().hour + 1) % 24
                    if _h_sr >= 23 or _h_sr < 7:
                        break
                    if soba == 2:
                        _sport_brend = any(b in naslov.lower() for b in ("nike", "adidas", "jordan", "new balance", "skechers", "salomon", "puma", "asics", "under armour", "reebok", "converse", "vans", "hoka"))
                        if not (_sport_brend and pop >= 25 and any(k in naslov.lower() for k in ("patik", "jakn", "cipel", "cizm", "čizm", "trenerk", "duks"))): 
                            continue
                    if "_po_sobi_radnja" not in locals(): _po_sobi_radnja = {}
                    _klj_sr = f"{soba}:{naslov}"
                    _max_sr = 3 if any(a in (link + " " + radnja).lower() for a in ("shoppster", "gymbeam", "autogume", "tirendo", "dognet")) else 1
                    if ukupno >= 25 or _po_sobi_radnja.get(_klj_sr, 0) >= _max_sr:
                        break
                    PLAFONI = {2:16000, 3:14500, 9:13000, 274:11000, 271:18000, 4:28000, 7:18000, 250:45000, 6:85000, 5:6000, 8:69000}
                    if nova > PLAFONI.get(soba, 45000) or (stara > nova * 2.35):
                        continue
                    if any(w in naslov.lower() for w in ("brusilic", "busilic", "bušilic", "srafilic", "šrafilic", "testera", "kompresor")) and nova > 18000:
                        continue
                    _ok_ep, _znacka = (True, "") if soba in (8, 271) else proveri_eponuda_cenu(" ".join(__import__("re").sub(r"\b[A-Z0-9]{6,}\b", "", naslov).split()[:4]) or naslov, nova)
                    if not _ok_ep:
                        continue
                    _usteda = stara - nova
                    if _znacka:
                        msg = _znacka + msg
                    if "Ušteda:" not in msg and _usteda > 0:
                        msg = msg.replace("RSD</b>", f"RSD</b>\n💰 Ušteda: <b>{_usteda:,.0f} RSD</b>", 1)
                    if not _rad_m.posalji_telegram(msg, soba_id=soba, link=link, slika=slika): continue
                    poslato.add(kljuc)
                    ukupno += 1; ukupno_radnja += 1; _po_sobi_radnja[_klj_sr] = _po_sobi_radnja.get(_klj_sr, 0) + 1
        except Exception as e:
            print(radnja, "info:", e)
    _pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    _pc["_xml_poslato"] = list(poslato)[-4000:]
    json.dump(_pc, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("DOGNET XML POSLATO:", ukupno)

if __name__ == "__main__":
    pokreni()

try:
    import drzavni_cenovnici
    drzavni_cenovnici.pokreni_drzavne()
except Exception as _ed:
    print("Drzavni info:", _ed, flush=True)




import telemetrija; telemetrija.generisi_izvestaj()

if __name__ == "__main__":
    try:
        import asyncio, grupa3_js
        asyncio.run(grupa3_js.main())
    except Exception as _eg3:
        print("Grupa3 info:", _eg3, flush=True)

