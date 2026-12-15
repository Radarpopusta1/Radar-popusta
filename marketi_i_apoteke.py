import gzip, html, json, os, random, re, subprocess, urllib.parse, urllib.request
import datetime as _dt

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"
BRENDOVI = ("nike","air max","air force","jordan","adidas","ultraboost","samba","gazelle","new balance","skechers","puma","reebok","asics","salomon","under armour","converse","vans","hoka","bosch","makita","dewalt","einhell","black+decker","metabo","karcher","parkside","chicco","cybex","maxi cosi","peg perego","kinderkraft","inglesina","avent","pampers","lego","playmobil","hot wheels","barbie","samsung","lg ","sony","philips","xiaomi","apple","iphone","lenovo","hp ","asus","acer","jbl","playstation","ps5","nintendo","dyson","delonghi","tefal","rowenta","gorenje","beko","dior","chanel","versace","hugo boss","armani","calvin klein","paco rabanne","carolina herrera","ysl","lancome","tom ford","jean paul gaultier","la roche","bioderma","eucerin","cerave","vichy","uriage","avene","optimum","dymatize","scitec","biotech","michelin","continental","goodyear","bridgestone","pirelli","tommy hilfiger","guess","lacoste","levis","diesel","replay","napapijri","the north face","columbia","jack wolfskin","helly hansen","superdry","gant","ralph lauren","timberland","pepe jeans","boss","emporio armani","liu jo","karl lagerfeld","zara","mango","reserved","sinsay","mohito","h&m","legend","mona","sonax","turtle wax","liqui moly","motul","castrol","varta","exide","dunlop","hankook","sava","tigar","samsonite","american tourister")
SR_HITOVI = ('patike','trenerka','busilica','bušilica','brusilica','srafilica','šrafilica','testera','kompresor','set alata','gedore','aku busilica','aku bušilica','udarna busilica','udarna bušilica','hilti','cirkular','ubodna testera','motorna testera','aparat za varenje','inverter','perac pod pritiskom','perač pod pritiskom','hidropak','pumpa za vodu','agregat','kosilica','kosačica','trimer','duvac lisca','duvač lišća','prskalica','merdevine','laserski nivelir','glodalica','blanja','polirka','cekic','čekić','kljuc','ključ','klesta','klešta','srafciger','šrafciger','baterija 18v','kofer za alat','kolica','auto sedi','krevetac','hranilica','pelene','trotinet','lego','tricikl','guralica','monitor za bebe','sterilizator','pumpica za izmlazanje','televizor','smart tv','air fryer','friteza','usisiva','aparat za kafu','espresso','pametni sat','smartwatch','slusalic','slušalic','laptop','playstation','ps5','monitor','tastatura','projektor','soundbar','zvucnik','zvučnik','pegla','parna stanica','masina za ves','mašina za veš','masina za sudove','frizider','frižider','klima','grejalica','konvektor','radijator','preciscivac vazduha','prečišćivač vazduha','mikrotalasna','blender','mikser','parfem','eau de parfum','whey','protein','kreatin','kolagen','omega','magnezijum','tlakomer','inhalator','elektricna cetkica','garnitura','krevet','dusek','dušek','ormar','komoda','fotelja','trpezarij','tepih','posteljina','zimske gume','letnje gume','all season','sve sezone','skije','pancerice','ski jakna','ski pantalone','ski oprema','sobni bicikl','traka za trcanje','tegovi','bucice','bućice','kofer','zimska jakna','perjana jakna','ranac','torba','akumulator','motorno ulje','auto kozmetika','patosnice','brisaci','punjac akumulatora','krovni kofer','lanci za sneg','kamera za auto','kaput','dukserica','farmerke','haljina','prsluk')

def odredi_sobu(naslov, kat="", def_soba=6):
    t = (str(naslov) + " " + str(kat)).lower()
    if any(w in t for w in ("zimske gume","letnje gume","all season","sve sezone","autogume","tirendo","205/55","195/65","225/45","akumulator","motorno ulje","lanci za sneg","patosnice","auto kozmetika")) or (any(r in t for r in ("r15","r16","r17","r18")) and any(g in t for g in ("gum","pneumatik","michelin","continental","goodyear","bridgestone","pirelli","dunlop","hankook","sava","tigar"))): return 271, "#auto"
    if any(w in t for w in ("bušilic","busilic","brusilic","testera","šrafilic","srafilic","kompresor","varenje","agregat","hidropak","perač pod pritiskom","perac pod pritiskom","trimer","kosačic","kosacic","kosilic","gedor","set alata","makita","dewalt","einhell","metabo","parkside","hilti","okov","woby","uradi sam","bosch gsr","bosch gbh","bosch gws","ključ","ključevi","odvijač","klešta","čeki","burgij","libela","kruna")): return 1188, "#alati"
    if any(w in t for w in ("lego","igračk","igrack","lutk","playmobil","hot wheels","barbie","slagalic","društvena igra","drustvena igra","plišani","plisani","tricikl","guralica")): return 7, "#igracke"
    if any(w in t for w in ("pelene","pampers","kolica za bebe","dečija kolica","decija kolica","auto sediste","auto sedište","krevetac","hranilica","sterilizator","pumpica za izmlazanje","chicco","cybex","peg perego","kinderkraft","maxi cosi")): return 4, "#bebe"
    if any(w in t for w in ("patik","sneaker","kopačk","kopack","trenerk","dres","nike","adidas","puma","reebok","asics","salomon","under armour","new balance","skechers","skije","pancerice","ski jakna")): return 2, "#patike"
    if any(w in t for w in ("parfem","eau de parfum","eau de toilette","krema za lice","serum","šampon","sampon","šmink","smink","maskara","kozmetik")): return 750, "#parfemi"
    if any(w in t for w in ("whey","protein","kreatin","kolagen","omega","magnezijum","vitamin","suplement","tlakomer","inhalator","apotek","zdravlj")): return 274, "#apoteke"
    if any(w in t for w in ("televizor","smart tv","laptop","telefon","iphone","samsung galaxy","slušalic","slusalic","frižider","frizider","veš mašin","ves masin","mašina za sudove","usisivač","usisivac","air fryer","friteza","aparat za kafu","espresso","klima","monitor","playstation","ps5","pegla","mikser","blender")): return 6, "#tehnika"
    if any(w in t for w in ("garnitura","krevet","dušek","dusek","ormar","komoda","fotelja","trpezarij","stolica","tepih","zavesa","posteljina","nameštaj","namestaj","tiganj","šerpa","serpa")): return 250, "#kuca"
    if any(w in t for w in ("helank","šorts","sorts","grudnjak","sportski top","haljin","jakn","majic","džemper","dzemper","duks","farmer","pantalone","cipele","čizme","cizme","sandale","torb","ranac","kofer","kaput","prsluk","sako","suknja","novčanik","novcanik","čarape","carape","kapa")): return 9, "#moda"
    tags = {271:"#auto",9:"#moda",750:"#parfemi",3:"#parfemi",274:"#apoteke",4:"#bebe",7:"#igracke",6:"#tehnika",2:"#patike",250:"#kuca",1188:"#alati",8:"#putovanja",5:"#marketi"}
    s = int(def_soba) if str(def_soba).isdigit() else 6
    return s, tags.get(s, "#akcija")

def parsiraj_cenu(s):
    if not s: return 0.0
    nums = re.findall(r"[0-9]+[.,]?[0-9]*", str(s).replace(" ", ""))
    if not nums: return 0.0
    v = nums[0]
    if "," in v and "." in v:
        v = v.replace(".", "").replace(",", ".") if v.rfind(",") > v.rfind(".") else v.replace(",", "")
    elif "." in v and len(v.split(".")[-1]) == 3:
        v = v.replace(".", "")
    elif "," in v:
        v = v.replace(",", ".")
    try: return float(v)
    except Exception: return 0.0

def izvuci_tag(blok, imena):
    for ime in imena:
        m = re.search(rf"<(?:[a-zA-Z0-9_]+:)?{ime}\b[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</(?:[a-zA-Z0-9_]+:)?{ime}>", blok, re.I | re.S)
        if m and m.group(1).strip():
            return html.unescape(m.group(1).strip())
    return ""

def deal_score(naslov, stara, nova, link, soba):
    nl = str(naslov).lower()
    pop = round((1 - nova / stara) * 100) if stara > nova > 0 else 30
    s = random.uniform(0, 10)
    if any(a in str(link).lower() for a in ("shoppster","gymbeam","autogume","tirendo","dognet","tpo.lu")): s += 45
    if any(b in nl for b in BRENDOVI): s += 90
    if any(h in nl for h in SR_HITOVI): s += 35
    if 2500 <= nova <= 45000: s += 25
    if int(soba) in (274, 750, 4, 7, 1188, 271, 6, 250, 2): s += 20
    ust = (stara - nova) if stara > nova else 0
    if ust >= 15000: s += 60
    elif ust >= 8000: s += 35
    elif ust >= 3000: s += 15
    return s + round(int(pop) * 1.2)

def posalji_tg(tekst, soba=None, link=None, slika=None, **kwargs):
    try:
        import radar as _rad_m
        return _rad_m.posalji_telegram(tekst, soba_id=soba, link=link, slika=slika)
    except Exception:
        return False

def pokreni():
    import radar as _rad_m
    _h_sr = (_dt.datetime.utcnow().hour + 1) % 24
    if _h_sr >= 23 or _h_sr < 7:
        print("TIHI NOCNI REZIM (23:00-07:00h): preskacem XML slanje.")
        return

    _pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    poslato = set(_pc.get("_xml_poslato", []))
    ukupno = 0
    stat = {"kandidati": 0, "ep_odbijeno": 0, "prag_odbijeno": 0, "limit_odbijeno": 0}
    PRAGOVI = {6:(2000,20,6), 2:(2000,28,6), 9:(1500,28,6), 750:(800,25,6), 250:(1500,22,6), 4:(1000,20,6), 7:(800,25,6), 1188:(1500,20,6), 274:(600,20,6), 271:(1200,15,6), 5:(150,20,6), 8:(1500,15,6)}
    PLAFONI = {2:18000, 750:15000, 9:16000, 274:12000, 271:18000, 4:32000, 7:20000, 250:48000, 1188:45000, 6:90000, 5:6000, 8:69000}

    for linija in open("feed_urlovi.txt", encoding="utf-8"):
        linija = linija.strip()
        if not linija or linija.startswith("#") or "|" not in linija:
            continue
        delovi = linija.split("|")
        radnja, url = delovi[0].strip(), delovi[1].strip()
        def_soba = int(delovi[2].strip()) if len(delovi) > 2 and delovi[2].strip().isdigit() else 6
        try:
            tmp = "feed_trenutni.xml"
            if os.path.exists(tmp): os.remove(tmp)
            subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "-o", tmp, url], check=True)
            raw = open(tmp, "rb").read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            tekst = raw.decode("utf-8", errors="ignore")
            blokovi = re.findall(r"<(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)\b[^>]*>.*?</(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)>", tekst, re.I | re.S)
            print(f"{radnja} ucitano artikala: {len(blokovi)}", flush=True)

            kandidati = []
            for b in blokovi:
                naslov = izvuci_tag(b, ["title", "productname", "name"])
                link = izvuci_tag(b, ["link", "url"])
                slika = izvuci_tag(b, ["image_link", "mainImage", "imgurl", "image"])
                kat = izvuci_tag(b, ["product_type", "fileUnder", "google_product_category", "categorytext"])
                if not naslov or not link:
                    continue
                reg = parsiraj_cenu(izvuci_tag(b, ["regularPrice", "regular_price", "old_price", "price_before_discount"]))
                pr = parsiraj_cenu(izvuci_tag(b, ["price", "price_vat"]))
                sale = parsiraj_cenu(izvuci_tag(b, ["sale_price", "clubPrice", "price_vat", "discount_price", "special_price"]))
                if reg > pr > 0: stara, nova = reg, pr
                elif pr > sale > 0: stara, nova = pr, sale
                else: stara, nova = 0.0, pr

                if nova <= 0:
                    continue
                soba, tag = odredi_sobu(naslov, kat, def_soba)
                kljuc = f"{radnja}:{naslov[:45]}:{int(nova)}"
                if kljuc in poslato:
                    continue

                je_guma = (soba == 271 and any(r in naslov.lower() for r in ("r15","r16","r17","r18")) and 4500 <= nova <= 16500)
                if je_guma and stara <= nova:
                    pop, stara = 25, 0.0
                elif stara > nova and stara <= nova * 3.5:
                    pop = round((1 - nova / stara) * 100)
                    if pop < 15 or pop > 82:
                        continue
                else:
                    continue

                sc = deal_score(naslov, stara, nova, link, soba)
                kandidati.append((sc, pop, naslov[:95], stara, nova, link, slika, soba, tag, kljuc, je_guma))

            kandidati.sort(key=lambda x: x[0], reverse=True)
            stat["kandidati"] += len(kandidati)

            po_sobi_kand = {}
            for sc, pop, naslov, stara, nova, link, slika, soba, tag, kljuc, je_guma in kandidati:
                if ukupno >= 20:
                    break
                min_c, _, max_k = PRAGOVI.get(soba, (1200, 20, 6))
                je_br = any(b in naslov.lower() for b in BRENDOVI)
                min_p = ({2:30,6:15,1188:15,750:18,4:18,274:18,271:18,9:25,7:25,250:25}.get(soba,20) if je_br else {2:35,6:30,1188:30,750:32,4:32,274:32,271:32,9:35,7:35,250:35}.get(soba,30))
                if nova < min_c or nova > PLAFONI.get(soba, 48000) or pop < min_p or po_sobi_kand.get(soba, 0) >= max_k:
                    continue
                if not je_guma and not _rad_m._proveri_naucni_prag(soba, naslov, stara, nova):
                    stat["prag_odbijeno"] += 1
                    continue
                if soba in (8, 271) or je_guma:
                    ok_ep, znacka = True, ""
                else:
                    kratak = " ".join(re.sub(r"\b[A-Z0-9]{6,}\b", "", naslov).split()[:4]) or naslov
                    ok_ep, znacka = _rad_m.proveri_eponuda_cenu(kratak, nova)
                if not ok_ep:
                    stat["ep_odbijeno"] += 1
                    continue

                if stara > nova:
                    usteda = stara - nova
                    cena_txt = f"❌ Stara cena: <s>{stara:,.0f} RSD</s>\n✅ Nova cena: <b>{nova:,.0f} RSD</b>\n💰 Ušteda: <b>{usteda:,.0f} RSD</b>".replace(",", ".")
                    naslov_pop = f"-{pop}%"
                else:
                    cena_txt = f"✅ Akcijska cena: <b>{nova:,.0f} RSD</b>".replace(",", ".")
                    naslov_pop = "TOP CENA"

                msg = f"{znacka}🔥 <b>PAD CENE ({radnja}) {naslov_pop}</b>\n\n📦 <b>{naslov}</b>\n{cena_txt}\n👉 <a href=\"{link}\">Pogledaj ponudu</a>\n{tag}"
                if _rad_m.posalji_telegram(msg, soba_id=soba, link=link, slika=slika or None):
                    poslato.add(kljuc)
                    po_sobi_kand[soba] = po_sobi_kand.get(soba, 0) + 1
                    ukupno += 1
                else:
                    stat["limit_odbijeno"] += 1
        except Exception as e:
            print(f"{radnja} info: {e}", flush=True)

    _pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    _pc["_xml_poslato"] = list(poslato)[-4000:]
    json.dump(_pc, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"DOGNET XML POSLATO: {ukupno} | Statistika: {stat}", flush=True)

if __name__ == "__main__":
    pokreni()
