# -*- coding: utf-8 -*-
import re, statistics

SMECE_NAZIVI = (
    "opsirnije", "opširnije", "detaljnije", "pogledaj", "akcija", "sok cena",
    "šok cena", "kupi odmah", "dodaj u korpu", "nema na stanju", "rasprodato", "proizvodi do", "recenzija", "boja crna", "boja bela", "pretrazi po", "preporuka popust"
)

def je_validan_naziv_za_objavu(naziv: str) -> bool:
    if re.match(r"^\d{0,4}\s*boja\b", str(naziv or "").strip(), flags=re.IGNORECASE):
        return False
    if not naziv:
        return False
    cist = re.sub(r"[^a-zA-Z0-9čćžšđČĆŽŠĐ]+", " ", str(naziv)).strip().lower()
    if len(cist) < 10:
        return False
    if any(s == cist or cist.startswith(s + " ") for s in SMECE_NAZIVI):
        return False
    if ">>>" in str(naziv) or "<<<" in str(naziv):
        return False
    return True

def _mapiraj_12_soba(txt, trenutna):
    if any(w in txt for w in ("solun", "grcka", "grčka", "letovanje", "zimovanje", "aranzman", "aranžman", "noci", "noći", "hotel", "kontiki", "argus", "travelland", "filip travel")):
        return 8
    if any(w in txt for w in ("guma", "gume", "bridgestone", "kleber", "barum", "michelin", "tirendo", "autogume", "akumulator", "motorno ulje", "brisaci", "brisači")):
        return 271
    if any(w in txt for w in ("brusilica", "busilica", "bušilica", "testera", "kosilica", "trimmer", "trimer", "alat", "woby", "okov", "basta", "bašta", "saksija")):
        return 1188
    if any(w in txt for w in ("apoteka", "vitamin", "magnezijum", "probiotik", "lek ", "kapsule za", "jankovic", "benu", "srbotrade", "lilly apoteka", "suplement", "ogistra")):
        return 274
    if any(w in txt for w in ("parfem", "toaletna voda", "krema", "serum", "maskara", "puder", "karmin", "paleta", "hailait", "hajlajter", "cetkica za zube", "četkica za zube", "oral-b", "jasmin", "alexandar cosmetics", "fabuspot", "dm ")):
        return 3
    if any(w in txt for w in ("igracka", "igračka", "plisana", "plišana", "lego", "lutka", "tricikl", "gejming", "gaming", "ps5", "nintendo", "switch", "fc27", "game centar", "games rs", "dexy", "vulkan")):
        return 7
    if any(w in txt for w in ("pelene", "kolica", "bebi", "bebe", "menda", "aksa")):
        return 4
    if any(w in txt for w in ("haljina", "farmerke", "kosulja", "košulja", "majica", "dukserica", "jakna", "carape", "čarape", "sorts", "šorts", "pantalon", "sinsay", "fashion & friends", "tom tailor")):
        return 9
    if any(w in txt for w in ("patike", "kopacke", "kopačke", "trenerka", "cipele", "cizme", "čizme", "sport vision", "extra sports", "buzz", "intersport", "run n more", "n sport", "djaksport")):
        return 2
    if any(w in txt for w in ("ikea", "kallax", "vinterfint", "sanela", "navlaka", "jastucic", "jastučić", "solja", "šolja", "soljica", "šoljica", "garnitura", "tanjir", "servis za", "tiganj", "serpa", "šerpa", "posteljina", "stolica", "fotelja", "orman", "usisivac", "usisivač", "odvlazivac", "odvlaživač", "ovlazivac", "ovlaživač", "friteza", "aparat za kafu", "matis", "jysk", "stefantekstil")):
        return 250
    if any(w in txt for w in ("kafa", "secer", "šećer", "ulje", "mleko", "cokolada", "čokolada", "deterdzent", "deterdžent", "hrana za pse", "hrana za macke", "petspot", "maxi", "lidl", "idea", "univerexport", "persu", "gomex")):
        return 5
    if any(w in txt for w in ("televizor", "telefon", "laptop", "slusalice", "slušalice", "tastatura", "monitor", "gigatron", "tehnomanija", "computerland", "atom", "ekupi")):
        return 6
    return trenutna

def odredi_sobu(naziv: str, kategorija: str = "", radnja: str = "", podrazumevana=0) -> int:
    _n_low = str(naziv or "").lower()
    if any(w in _n_low for w in ("skafand", "jakna", "jakne", "kaput", "pantalone", "dukseric", "trenerk")):
        return 2
    if not je_validan_naziv_za_objavu(naziv):
        return 0
    txt = f" {naziv} {kategorija} {radnja} ".lower()

    if any(w in txt for w in ("aviasales", "avio karte", "avio-karte", "letovi", "let iz beograda", "aranzman", "aranžman", "letovanje", "zimovanje", "hotel ", "putovanje", "kofer")):
        return 2

    if any(w in txt for w in ("auto guma", "guma za", "zimske gume", "letnje gume", "all season", "pneumatik", "felne", "ratkapne", "akumulator", "motorno ulje", "antifriz", "brisaci", "brisači", "auto kozmetika", "patosnice")):
        return 6

    if any(w in txt for w in ("glodalica", "burgija", "testera", "busilica", "bušilica", "brusilica", "srafilica", "šrafilica", "aku ", "ubodna", "cekic busilica", "čekić bušilica", "kompresor", "aparat za varenje", "lemilica", "gedore", "kljuc ", "ključ ", "odvijac", "odvijač", "metar ", "libela", "makita", "einhell", "dewalt", "parkside", "villager", "wurth", "woby", "trimer", "kosilica", "motorna testera", "crevo za zalivanje", "bastenski", "baštenski", "cetka za ciscenje podova", "četka za čišćenje podova")):
        return 6

    if any(w in txt for w in ("eau de parfum", "eau de toilette", "edp", "edt", "parfem", "toaletna voda", "parfemska voda", "karl lagerfeld", "versace", "hugo boss", "dior", "chanel", "arman", "lancome", "ysl", "givenchy", "burberry", "calvin klein", "davidoff", "gucci", "paco rabanne", "carolina herrera")):
        return 3

    if any(w in txt for w in ("apoteka", "benu", "srbotrade", "jankovic", "janković", "vitamin", "magnezijum", "cink", "probiotik", "bivits", "terranova", "solgar", "natural wealth", "eucerin", "la roche", "vichy", "bioderma", "cerave", "uriage", "avene", "aparat za pritisak", "inhalator", "toplomer", "gymbeam", "protein", "whey", "kreatin", "creatine", "bcaa", "glutamin", "omega 3", "ogistra", "pansport", "suplement")):
        return 3

    if any(w in txt for w in ("kolica za bebe", "auto sediste", "auto sedište", "krevetac", "cucla", "flasica za bebe", "flašica za bebe", "pampers", "pelene")):
        return 4
    if any(w in txt for w in ("lego", "igracka", "igračka", "lutka", "plisani", "plišani", "drustvena igra", "društvena igra", "slagalica", "puzzle")):
        return 4

    if any(w in txt for w in ("patike", "kopacke", "kopačke", "trenerka", "trenerke", "duks", "dukserica", "helanke", "jakna", "prsluk", "sorc", "šorc", "nike", "adidas", "new balance", "under armour", "puma", "reebok", "asics", "salomon", "north face", "ellesse", "champion", "buzz", "sport vision", "djaksport", "bicikl", "trotinet", "tegovi", "skije")):
        return 2

    if any(w in txt for w in ("cenoteka", "maxi", "idea ", "roda ", "lidl", "univerexport", "dis ", "kafa", "espresso", "nescafe", "jacobs", "lavazza", "grand kafa", "doncafe", "caj ", "čaj ", "ronnefeldt", "cokolada", "čokolada", "keks", "napolitanke", "nutella", "mleko", "jogurt", "sir ", "kackavalj", "kačkavalj", "meso", "svinjski", "pileci", "pileći", "juneci", "juneći", "prsuta", "pršuta", "kulen", "ulje ", "brasno", "brašno", "secer", "šećer", "pivo", "vino", "sok ", "deterdzent", "deterdžent", "omeksivac", "omekšivač", "toalet papir")):
        return 5

    if any(w in txt for w in ("posteljina", "jorgan", "jastuk", "dusek", "dušek", "zavesa", "tepih", "stolica", "sto ", "ormar", "polica", "lampa", "luster", "tiganj", "serpa", "šerpa", "lonac", "set nozeva", "set noževa", "tanjir", "case ", "čaše ", "jysk", "ikea", "matis", "stefan tekstil")):
        return 9

    if any(w in txt for w in ("avio karta", "avio-karta", "avionska karta", "let iz", "povratni let", "letovi", "aranzman", "aranžman", "letovanje", "zimovanje", "putovanje", "hotel ", "apartman", "booking", "aviasales", "wizz air", "air serbia", "esim", "yesim")):
        return 8
    if any(w in txt for w in ("maskara", "puder", "karmin", "ruz za usne", "ruž za usne", "krema za lice", "serum za lice", "sampon", "šampon", "alexandar cosmetics", "fabuspot", "jasmin", "lilly", "dm ")):
        return 3
    if any(w in txt for w in ("haljina", "farmerke", "pantalone", "kosulja", "košulja", "torba", "novcanik", "novčanik", "sat ", "naocare", "naočare")):
        return 2

    if any(w in txt for w in ("televizor", "smart tv", "oled", "qled", "samsung", "lg ", "sony", "hisense", "tcl", "telefon", "iphone", "galaxy", "xiaomi", "redmi", "poco", "motorola", "honor", "realme", "ipad", "tablet", "laptop", "macbook", "lenovo", "asus", "acer", "dell", "hp ", "monitor", "tastatura", "mis ", "miš ", "slusalice", "slušalice", "zvucnik", "zvučnik", "jbl", "playstation", "ps5", "xbox", "ves masina", "veš mašina", "frizider", "frižider", "zamrzivac", "zamrzivač", "sporet", "šporet", "rerna", "masina za sudove", "mašina za sudove", "klima uredjaj", "klima uređaj", "usisivac", "usisivač", "pegla", "mikser", "blender", "air fryer", "friteza", "mikrotalasna", "bojler", "gorenje", "beko", "bosch", "candy", "whirlpool", "electrolux", "miele", "alfa plam", "vox", "tesla", "gigatron", "tehnomanija", "ekupi", "ct shop", "bc group")):
        return 6

    try:
        return int(podrazumevana or 0)
    except Exception:
        return 0

def koriguj_sobu(radnja="", naziv="", soba_id=0, tekst="", *args):
    novi = odredi_sobu(f"{naziv} {tekst}", "", radnja, soba_id)
    return (novi if novi else int(soba_id or 0)), ""

def proveri_realni_popust(kljuc="", cena_akcija=0.0, cena_stara=0.0, ep_min=0.0, baza=None, soba_id=0, *args):
    ca = float(cena_akcija or 0)
    cs = float(cena_stara or 0)
    ep = float(ep_min or 0)
    if ca <= 0:
        return False, "Neispravna cena"
    if ep > 0 and ca > ep * 1.04:
        return False, f"Skuplje od ePonude ({ca} > {ep})"
    min_pop = 15 if int(soba_id or 0) == 5 else 20
    if cs > ca:
        pop = round((1 - ca / cs) * 100)
        if pop < min_pop:
            return False, f"Mali popust ({pop}%)"
        if ep > 0 and ca <= ep:
            return True, "NIVO 1: TOP PONUDA • ISPOD TRŽIŠNOG PROSEKA"
        return True, f"NIVO 2: Proveren pad -{pop}%"
    if ep > 0 and ca < ep * 0.85:
        return True, "NIVO 1: TOP PONUDA • ISPOD TRŽIŠNOG PROSEKA"
    return True, "NIVO 2: Tržišno verifikovano"


# TOKEN_SET_MOTOR
_POSLATI_TOKENI = []

def tokenizuj_naziv(naziv: str) -> set:
    stop = {"za", "sa", "od", "na", "u", "i", "ili", "po", "kom", "set", "akcija", "snizenje", "novo", "rsd", "eur"}
    reci = re.findall(r"[a-zA-Z0-9čćžšđČĆŽŠĐ]{2,}", str(naziv).lower())
    return {r for r in reci if r not in stop and not r.isdigit()}

def je_token_duplikat(naziv: str, prag: float = 0.78) -> bool:
    t1 = tokenizuj_naziv(naziv)
    if len(t1) < 3:
        return False
    for t2 in _POSLATI_TOKENI[-400:]:
        presek = len(t1 & t2)
        manji = min(len(t1), len(t2))
        if manji >= 3 and (presek / manji) >= prag:
            return True
    _POSLATI_TOKENI.append(t1)
    return False


# PRICE_PARSER_POMOCNIK
def parsiraj_cenu_pametno(tekst: str):
    s = str(tekst or "").strip()
    if not s:
        return 0.0, ""
    try:
        from price_parser import Price
        p = Price.fromstring(s)
        if p.amount_float and p.amount_float > 0:
            return float(p.amount_float), str(p.currency or "").upper()
    except Exception:
        pass
    val = "EUR" if ("€" in s or "eur" in s.lower()) else "RSD"
    m = re.search(r"(\d[\d\.\s]*)(?:,\d{1,2})?", s)
    if not m:
        return 0.0, val
    cist = re.sub(r"[\.\s]", "", m.group(1))
    return (float(cist) if cist.isdigit() else 0.0), val
