import os, re, json, random, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "@radarpopusta")
BAZA_FAJL = "prodavnice_cene.json"

SAJTOVI = [('Tehnika', 'ComputerLand', 'https://www.computerland.rs'), ('Tehnika', 'Monitor System', 'https://www.monitor.rs'), ('Tehnika', 'Xiaomi Srbija', 'https://mi-srbija.rs'), ('Tehnika', 'iStyle', 'https://istyle.rs'), ('Tehnika', 'Macola', 'https://macola.rs'), ('Tehnika', 'Games.rs', 'https://www.games.rs'), ('Tehnika', 'VipHouse', 'https://viphouse.rs'), ('Tehnika', 'Atom Computers', 'https://atom.rs'), ('Tehnika', 'Exceed', 'https://www.exceed.rs'), ('Tehnika', 'List Computers', 'https://www.list.rs'), ('Tehnika', 'Konovo', 'https://konovo.rs'), ('Tehnika', 'Laptop Centar', 'https://www.laptopcentar.rs'), ('Sport i patike', 'N Sport', 'https://www.n-sport.net'), ('Sport i patike', 'Intersport', 'https://www.intersport.rs'), ('Sport i patike', 'Dunk Shop', 'https://www.dunkshop.rs'), ('Sport i patike', 'Decathlon', 'https://www.decathlon.rs'), ('Sport i patike', 'Under Armour RS', 'https://underarmour.rs'), ('Sport i patike', 'Planet Bike', 'https://planetbike.rs'), ('Sport i patike', 'Markoni Sport', 'https://www.markonisport.rs'), ('Sport i patike', 'Ring Sport', 'https://www.ringsport.rs'), ('Moda i obuca', 'Office Shoes', 'https://www.officeshoes.rs'), ('Moda i obuca', 'Springfield', 'https://myspringfield.com'), ('Moda i obuca', 'Women Secret', 'https://womensecret.com'), ('Moda i obuca', 'MiaMaya', 'https://miamaya.rs'), ('Moda i obuca', 'Metro Obuca', 'https://obucametro.rs'), ('Dom i namestaj', 'JYSK Srbija', 'https://jysk.rs'), ('Dom i namestaj', 'Emmezeta', 'https://www.emmezeta.rs'), ('Dom i namestaj', 'Forma Ideale', 'https://www.formaideale.rs'), ('Dom i namestaj', 'Vitorog', 'https://vitorogpromet.rs'), ('Dom i namestaj', 'Dormeo', 'https://www.dormeo.rs'), ('Dom i namestaj', 'Vitapur', 'https://www.vitapur.rs'), ('Dom i namestaj', 'Simpo', 'https://www.simpo.rs'), ('Dom i namestaj', 'Matis', 'https://matis.rs'), ('Dom i namestaj', 'Pepco', 'https://pepco.rs'), ('Dom i namestaj', 'Stefan Tekstil', 'https://www.stefantekstil.rs'), ('Alati i basta', 'Woby Haus', 'https://www.wobyhaus.co.rs'), ('Alati i basta', 'Okov', 'https://www.okov.rs'), ('Alati i basta', 'Crafter', 'https://www.crafter.rs'), ('Alati i basta', 'Gama Alati', 'https://www.gama-alati.rs'), ('Alati i basta', 'Od Igle Do Lokomotive', 'https://www.odigledolokomotive.rs'), ('Alati i basta', 'Garden.rs', 'https://www.garden.rs'), ('Kozmetika i apoteke', 'Jasmin', 'https://www.jasmin.rs'), ('Kozmetika i apoteke', 'Ultra Sun', 'https://www.ultrasun.rs'), ('Kozmetika i apoteke', 'Apoteka Jankovic', 'https://www.apotekajankovic.rs'), ('Kozmetika i apoteke', 'Apoteka Online', 'https://www.apotekaonline.rs'), ('Kozmetika i apoteke', 'Oaza Zdravlja', 'https://www.oazazdravlja.rs'), ('Kozmetika i apoteke', 'Apoteka Sunce', 'https://www.apotekasunce.rs'), ('Kozmetika i apoteke', 'Apoteka Valerijana', 'https://www.apotekavalerijana.rs'), ('Kozmetika i apoteke', 'GymBeam', 'https://gymbeam.rs'), ('Kozmetika i apoteke', 'Pansport', 'https://www.pansport.rs'), ('Kozmetika i apoteke', 'Proteini.si', 'https://www.proteini.si'), ('Kozmetika i apoteke', 'XSport', 'https://www.xsport.rs'), ('Deca i igracke', 'Menda', 'https://www.menda.rs'), ('Deca i igracke', 'Jungle Baby', 'https://www.junglebaby.rs'), ('Deca i igracke', 'Kocka.rs', 'https://www.kocka.rs'), ('Deca i igracke', 'Lego Store RS', 'https://lstore.rs'), ('Deca i igracke', 'Pollino', 'https://www.pollino.rs'), ('Deca i igracke', 'Kiddy Joy', 'https://www.kiddyjoy.rs'), ('Satovi i naocare', 'Diopta', 'https://www.diopta.rs'), ('Satovi i naocare', 'Optika Denic', 'https://www.optikadenic.rs'), ('Putovanja', 'Argus Tours', 'https://www.argus.rs'), ('Putovanja', 'Travelland', 'https://www.travelland.rs'), ('Putovanja', 'Odeon Travel', 'https://www.odeontravel.rs'), ('Putovanja', '1A Travel', 'https://www.1atravel.rs'), ('Putovanja', 'Fibula', 'https://www.fibula.rs'), ('Putovanja', 'Balkan Fun', 'https://www.balkanfun.rs'), ('Hrana i marketi', 'Maxi Online', 'https://www.maxi.rs'), ('Hrana i marketi', 'Lidl Srbija', 'https://www.lidl.rs'), ('Hrana i marketi', 'Super Vero', 'https://www.supervero.rs'), ('Hrana i marketi', 'Aman', 'https://www.aman.co.rs'), ('Hrana i marketi', 'Bio Spajz', 'https://www.biospajz.rs'), ('Hrana i marketi', 'Calix Pica', 'https://www.calix.rs'), ('Knjige i pokloni', 'Vulkan', 'https://www.knjizare-vulkan.rs'), ('Knjige i pokloni', 'Makart', 'https://www.makart.rs'), ('Auto i gume', 'Silux', 'https://www.silux.rs'), ('Pet shop', 'Pet Centar', 'https://www.pet-centar.rs'), ('Pet shop', 'Premium Pet', 'https://www.premiumpet.rs'), ('Pet shop', 'Pet Spot', 'https://www.petspot.rs')]

def odredi_sobu(naslov, kat, def_s):
    t = (naslov + " " + kat).lower()
    if any(w in t for w in ["patik", "trenerk", "dres", "nike", "adidas", "puma", "reebok", "bicikl", "sport", "fitnes"]): return 2, "#sport"
    if any(w in t for w in ["haljin", "jakn", "majic", "dzemper", "džemper", "duks", "farmer", "pantalone", "cipele", "torb", "sat ", "kosulj", "košulj", "odeca", "odeća"]): return 9, "#moda"
    if any(w in t for w in ["parfem", "krema", "serum", "sampon", "šampon", "smink", "šmink", "maskara", "kozmetik"]): return 3, "#parfemi"
    if any(w in t for w in ["protein", "kreatin", "vitamin", "omega", "magnezijum", "suplement", "apotek", "zdravlj"]): return 274, "#apoteke"
    if any(w in t for w in ["pelene", "kolica", "beb", "decij", "dečij", "igrack", "igračk", "lego", "knjig"]): return 4, "#bebe"
    if any(w in t for w in ["televizor", "telefon", "laptop", "slusalic", "slušalic", "frizider", "frižider", "ves masin", "veš mašin", "usisivac", "usisivač", "klima", "pegla", "mikser", "monitor"]): return 6, "#tehnika"
    if any(w in t for w in ["krevet", "ormar", "sto ", "stolic", "sofa", "dusek", "dušek", "posteljin", "tiganj", "busilic", "bušilic", "namestaj", "nameštaj", "alat", "basta", "bašta", "pas", "mack", "hrana za"]): return 250, "#kuca"
    return def_s, "#akcija"


SOBNA_MAPA = {
    "Tehnika": (6, "💻", "#tehnika #akcija"),
    "Sport i patike": (2, "👟", "#sport #patike #akcija"),
    "Moda i obuca": (9, "👗", "#moda #obuca #akcija"),
    "Kozmetika i apoteke": (3, "💄", "#kozmetika #drogerija #akcija"),
    "Dom i namestaj": (250, "🏠", "#dom #namestaj #akcija"),
    "Alati i basta": (250, "🛠️", "#alati #basta #akcija"),
    "Deca i igracke": (4, "🧸", "#deca #igracke #akcija"),
    "Satovi i naocare": (9, "⌚", "#satovi #naocare #akcija"),
    "Putovanja": (8, "✈️", "#putovanja #letovanje #akcija"),
    "Hrana i marketi": (10, "🛒", "#hrana #marketi #akcija"),
    "Knjige i pokloni": (4, "📚", "#knjige #pokloni #akcija"),
    "Auto i gume": (271, "🚗", "#auto #gume #akcija"),
    "Pet shop": (250, "🐾", "#petshop #ljubimci #akcija"),
}

def eponuda_ok(naziv, cena):
    try:
        q = urllib.parse.quote(" ".join(naziv.split()[:4]))
        u = "https://https://eponuda.com/uporedicene?ep=" + q
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla" + chr(47) + "5.0"})
        html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
        cene = []
        for m in re.findall(r"(\d[\d\.]{2,7})\s*(?:din|RSD)", html, re.I):
            v = float(m.replace(".", ""))
            if cena * 0.45 <= v <= cena * 2.5:
                cene.append(v)
        return True if not cene else (cena <= min(cene) * 1.04)
    except Exception:
        return True

def posalji_tg(tekst, soba):
    try:
        from radar import posalji_telegram as _pt_z
        _pt_z(tekst, soba_id=soba)
        return
    except Exception:
        pass
    if not TOKEN: return
    u = "https:" + chr(47)*2 + "api.telegram.org" + chr(47) + "bot" + TOKEN + chr(47) + "sendMessage"
    data = json.dumps({"chat_id": CHAT_ID, "message_thread_id": soba, "text": tekst, "parse_mode": "HTML", "disable_web_page_preview": False}).encode("utf-8")
    req = urllib.request.Request(u, data=data, headers={"Content-Type": "application" + chr(47) + "json"})
    urllib.request.urlopen(req, timeout=12).read()

def pokreni():
    baza = json.load(open(BAZA_FAJL, encoding="utf-8")) if os.path.exists(BAZA_FAJL) else {}
    poslato_zb = baza.setdefault("_zeleni_poslato", [])
    kandidati = []
    def obradi_sajt(stavka):
        kat, radnja, bazni_url = stavka
        lok = []
        for suf in (chr(47) + "akcija", chr(47) + "akcije", chr(47) + "popusti", chr(47) + "snizenje", ""):
            url = bazni_url.rstrip(chr(47)) + suf
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla" + chr(47) + "5.0"})
                html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
                blokovi = [(m.group(1), p.split(">", 1)[1][:450] if ">" in p else p[:1400]) for p in html.split("<a ")[1:] for m in [re.search(r"href=[\x22\x27]([^\x22\x27]+)[\x22\x27]", p[:180], re.I)] if m]
                for href, unut in blokovi[:120]:
                    cist = " ".join(re.sub(r"<[^>]+>", " ", unut).split())
                    if len(cist) < 12 or len(cist) > 130: continue
                    brojevi = [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{3,6})\s*(?:RSD|din)", cist, re.I)]
                    brojevi = [x for x in brojevi if 500 <= x <= 250000]
                    if len(brojevi) >= 2:
                        stara, nova = max(brojevi[:2]), min(brojevi[:2])
                        if stara > nova * 1.15 and nova >= stara * 0.25:
                            popust = round((1 - nova / stara) * 100)
                            naslov = re.sub(r"\d[\d\.,\s]*(?:RSD|din).*", "", cist, flags=re.I).strip(" -|•")
                            naslov = re.sub(r"\b(?:Brzi pregled|Dodaj u korpu|Detaljnije|Pogledaj|Kupi)\b", "", naslov, flags=re.I).strip(" -|•")
                            if len(naslov) < 8 or any(w in naslov.lower() for w in ["dostav", "isporuk", "besplatn", "korp", "prijav", "newsletter"]): continue
                            kljuc = f"{radnja}:{naslov[:40].lower()}"
                            if kljuc in poslato_zb: continue
                            if any(isinstance(v_a, (int, float)) and v_a > 0 and nova >= v_a * 0.90 and all(w in k_a.lower() for w in naslov.lower().split()[:2]) for k_a, v_a in baza.items()): continue
                            link = href if href.startswith("http") else bazni_url.rstrip(chr(47)) + chr(47) + href.lstrip(chr(47))
                            lok.append((popust, kat, radnja, naslov, stara, nova, link, kljuc))
                if lok: break
            except Exception:
                continue
        return lok
    with ThreadPoolExecutor(max_workers=18) as ex:
        for r_l in ex.map(obradi_sajt, SAJTOVI):
            kandidati.extend(r_l)
    kandidati.sort(key=lambda x: x[0], reverse=True)
    poslato_sad = 0
    koriscene_sobe = set()
    for popust, kat, radnja, naslov, stara, nova, link, kljuc in kandidati[:15]:
        if kat in koriscene_sobe: continue
        if eponuda_ok(naslov, nova):
            def_s, iko, tag = SOBNA_MAPA.get(kat, (6, "🔥", "#akcija #popusti"))
            soba, _ = odredi_sobu(naslov, kat, def_s)
            usteda = int(round(stara - nova))
            msg = (
                f"{iko} <b>{naslov}</b>\n"
                f"🏪 <b>{radnja}</b>\n"
                f"💰 <s>{int(round(stara)):,} RSD</s> ➡️ <b>{int(round(nova)):,} RSD</b> (-{popust}% | ušteda {usteda:,} RSD)\n"
                f"🔗 <a href=\"{link}\">Pogledaj ponudu<" + chr(47) + "a>\n\n"
                f"{tag} | @radarpopusta"
            ).replace(",", ".")
            posalji_tg(msg, soba)
            poslato_zb.append(kljuc)
            baza["_zeleni_poslato"] = poslato_zb[-800:]
            json.dump(baza, open(BAZA_FAJL, "w", encoding="utf-8"), ensure_ascii=False)
            print("ZELENI BAZEN POSLAO:", radnja, naslov, nova)
            koriscene_sobe.add(kat)
            poslato_sad += 1
            if poslato_sad >= 4: break

if __name__ == "__main__":
    pokreni()
