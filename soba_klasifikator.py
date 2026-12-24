# -*- coding: utf-8 -*-
import re

SMECE_NAZIVI = (
    "opsirnije", "opširnije", "detaljnije", "pogledaj", "akcija", "sok cena",
    "šok cena", "kupi odmah", "dodaj u korpu", "nema na stanju", "rasprodato"
)

def je_validan_naziv_za_objavu(naziv: str) -> bool:
    if not naziv:
        return False
    cist = re.sub(r"[^a-zA-Z0-9čćžšđČĆŽŠĐ]+", " ", naziv).strip().lower()
    if len(cist) < 10:
        return False
    if any(s == cist or cist.startswith(s + " ") for s in SMECE_NAZIVI):
        return False
    if ">>>" in naziv or "<<<" in naziv:
        return False
    return True

def odredi_sobu(naziv: str, kategorija: str = "", radnja: str = "", url: str = "") -> int:
    if not je_validan_naziv_za_objavu(naziv):
        return 0
    txt = f" {naziv} {kategorija} {radnja} {url} ".lower()

    # 1. PUTOVANJA (8)
    if any(w in txt for w in ("aviasales", "avio karte", "avio-karte", "letovi", "let iz beograda", "aranzman", "aranžman", "letovanje", "zimovanje", "hotel ", "putovanje", "kofer")):
        return 8

    # 2. AUTO & GUME (274)
    if any(w in txt for w in ("auto guma", "guma za", "zimske gume", "letnje gume", "all season", "pneumatik", "felne", "ratkapne", "akumulator", "motorno ulje", "antifriz", "brisaci", "brisači", "auto kozmetika", "patosnice")):
        return 274

    # 3. ALATI & BASTA (1188) - MORA PRE TEHNIKE zbog Bosch/Einhell alata!
    if any(w in txt for w in ("glodalica", "burgija", "testera", "busilica", "bušilica", "brusilica", "srafilica", "šrafilica", "aku ", "ubodna", "cekic busilica", "čekić bušilica", "kompresor", "aparat za varenje", "lemilica", "gedore", "kljuc ", "ključ ", "odvijac", "odvijač", "metar ", "libela", "makita", "einhell", "dewalt", "parkside", "villager", "wurth", "woby", "trimer", "kosilica", "motorna testera", "crevo za zalivanje", "bastenski", "baštenski", "cetka za ciscenje podova", "četka za čišćenje podova")):
        return 1188

    # 4. PARFEMI (3)
    if any(w in txt for w in ("eau de parfum", "eau de toilette", "edp", "edt", "parfem", "toaletna voda", "parfemska voda", "karl lagerfeld", "versace", "hugo boss", "dior", "chanel", "arman", "lancome", "ysl", "givenchy", "burberry", "calvin klein", "davidoff", "gucci", "paco rabanne", "carolina herrera")):
        return 3

    # 5. APOTEKE & SUPLEMENTI (750)
    if any(w in txt for w in ("apoteka", "benu", "srbotrade", "jankovic", "janković", "vitamin", "magnezijum", "cink", "probiotik", "bivits", "terranova", "solgar", "natural wealth", "eucerin", "la roche", "vichy", "bioderma", "cerave", "uriage", "avene", "aparat za pritisak", "inhalator", "toplomer", "gymbeam", "protein", "whey", "kreatin", "creatine", "bcaa", "glutamin", "omega 3", "ogistra", "pansport", "suplement")):
        return 750

    # 6. BEBE (4) & IGRACKE (7)
    if any(w in txt for w in ("kolica za bebe", "auto sediste", "auto sedište", "krevetac", "cucla", "flasica za bebe", "flašica za bebe", "pampers", "pelene")):
        return 4
    if any(w in txt for w in ("lego", "igracka", "igračka", "lutka", "plisani", "plišani", "drustvena igra", "društvena igra", "slagalica", "puzzle")):
        return 7

    # 7. PATIKE & SPORT (2)
    if any(w in txt for w in ("patike", "kopacke", "kopačke", "trenerka", "trenerke", "duks", "dukserica", "helanke", "jakna", "prsluk", "sorc", "šorc", "nike", "adidas", "new balance", "under armour", "puma", "reebok", "asics", "salomon", "north face", "ellesse", "champion", "buzz", "sport vision", "djaksport", "bicikl", "trotinet", "tegovi", "skije")):
        return 2

    # 8. HRANA & MARKETI (5)
    if any(w in txt for w in ("cenoteka", "maxi", "idea ", "roda ", "lidl", "univerexport", "dis ", "kafa", "espresso", "nescafe", "jacobs", "lavazza", "grand kafa", "doncafe", "caj ", "čaj ", "ronnefeldt", "cokolada", "čokolada", "keks", "napolitanke", "nutella", "mleko", "jogurt", "sir ", "kackavalj", "kačkavalj", "meso", "svinjski", "pileci", "pileći", "juneci", "juneći", "prsuta", "pršuta", "kulen", "ulje ", "brasno", "brašno", "secer", "šećer", "pivo", "vino", "sok ", "deterdzent", "deterdžent", "omeksivac", "omekšivač", "toalet papir")):
        return 5

    # 9. KUCA & DEKOR (250)
    if any(w in txt for w in ("posteljina", "jorgan", "jastuk", "dusek", "dušek", "zavesa", "tepih", "stolica", "sto ", "ormar", "polica", "lampa", "luster", "tiganj", "serpa", "šerpa", "lonac", "set nozeva", "set noževa", "tanjir", "case ", "čaše ", "jysk", "ikea", "matis", "stefan tekstil")):
        return 250

    # 10. MODA & KOZMETIKA (9)
    if any(w in txt for w in ("maskara", "puder", "karmin", "ruz za usne", "ruž za usne", "krema za lice", "serum za lice", "sampon", "šampon", "alexandar cosmetics", "fabuspot", "jasmin", "lilly", "dm ", "haljina", "farmerke", "pantalone", "kosulja", "košulja", "torba", "novcanik", "novčanik", "sat ", "naocare", "naočare")):
        return 9

    # 11. TEHNIKA & BELA TEHNIKA (6)
    if any(w in txt for w in ("televizor", "smart tv", "oled", "qled", "samsung", "lg ", "sony", "hisense", "tcl", "telefon", "iphone", "galaxy", "xiaomi", "redmi", "poco", "motorola", "honor", "realme", "ipad", "tablet", "laptop", "macbook", "lenovo", "asus", "acer", "dell", "hp ", "monitor", "tastatura", "mis ", "miš ", "slusalice", "slušalice", "zvucnik", "zvučnik", "jbl", "playstation", "ps5", "xbox", "ves masina", "veš mašina", "frizider", "frižider", "zamrzivac", "zamrzivač", "sporet", "šporet", "rerna", "masina za sudove", "mašina za sudove", "klima uredjaj", "klima uređaj", "usisivac", "usisivač", "pegla", "mikser", "blender", "air fryer", "friteza", "mikrotalasna", "bojler", "gorenje", "beko", "bosch", "candy", "whirlpool", "electrolux", "miele", "alfa plam", "vox", "tesla", "gigatron", "tehnomanija", "ekupi", "ct shop", "bc group")):
        return 6

    return 0

def koriguj_sobu(radnja="", naziv="", soba_id=0, tekst="", *args) -> int:
    novi = odredi_sobu(f"{naziv} {tekst}", "", radnja, tekst)
    return novi if novi else int(soba_id or 0)
