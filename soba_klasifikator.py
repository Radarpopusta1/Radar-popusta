import pametni_ucitelj
# -*- coding: utf-8 -*-
import re, statistics

SMECE_NAZIVI = (
    "opsirnije", "opširnije", "detaljnije", "pogledaj", "akcija", "sok cena",
    "šok cena", "kupi odmah", "dodaj u korpu", "nema na stanju", "rasprodato", "proizvodi do", "recenzija", "snižene cene", "snizene cene", "boja crna", "boja bela", "pretrazi po", "preporuka popust"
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

def _pravila_12_soba(txt):
    if any(w in txt for w in ("solun", "grck", "grčk", "letovanj", "zimovanj", "aranzman", "aranžman", "noci", "noći", "hotel", "kontiki", "argus", "travelland", "filip travel")):
        return 8
    if any(w in txt for w in ("gum", "bridgestone", "kleber", "barum", "michelin", "continental", "goodyear", "pirelli", "hankook", "tirendo", "autogum", "akumulat", "motorno ulj", "brisac", "brisač")):
        return 271
    if any(w in txt for w in ("brusil", "busil", "bušil", "burgij", "srafil", "šrafil", "tester", "kosilic", "trimer", "alat", "odvijac", "odvijač", "cekic", "čekić", "klesta", "klešta", "merdevin", "saksij", "bast", "bašt", "woby", "okov")):
        return 1188
    if any(w in txt for w in ("apotek", "vitamin", "magnezij", "probiot", "kapsul", "tablet", "sirup", "suplement", "protein", "kreatin", "aminokiselin", "kolagen", "omega", "jankovic", "benu", "srbotrade", "ogistra")):
        return 274
    if any(w in txt for w in ("parfem", "toaletna vod", "krem", "serum", "maskar", "puder", "karmin", "palet", "hajlajt", "cetkic", "četkic", "sampon", "šampon", "balzam", "dezodorans", "jasmin", "alexandar cosmetics", "fabuspot")):
        return 3
    if any(w in txt for w in ("igrack", "igračk", "plisan", "plišan", "lego", "lutk", "tricikl", "slagalic", "puzzl", "gejming", "gaming", "ps5", "ps4", "xbox", "nintendo", "switch", "dzojstik", "džojstik", "dexy", "vulkan")):
        return 7
    if any(w in txt for w in ("pelen", "kolic", "bebi", "bebe", "decj", "dečj", "decij", "dečij", "cucl", "flasic", "flašic", "krevetac", "menda", "aksa")):
        return 4
    if any(w in txt for w in ("duks", "majic", "jakn", "haljin", "farmerk", "kosulj", "košulj", "carap", "čarap", "pantalon", "sorts", "šorts", "dzemper", "džemper", "kaput", "prsluk", "pidzam", "pidžam", "helank", "bluz", "suknj", "donji ves", "donji veš", "sinsay", "fashion & friends", "tom tailor")):
        return 9
    if any(w in txt for w in ("patik", "kopack", "kopačk", "trenerk", "cipel", "cizm", "čizm", "sandal", "papuc", "papuč", "ranac", "tegovi", "bucic", "bučic", "prostirk", "sport vision", "extra sports", "buzz", "intersport", "run n more", "djaksport")):
        return 2
    if any(w in txt for w in ("petspot", "calibra", "royal canin", "brit care", "granul", "hrana za pse", "hrana za mack", "hrana za mačk", "ikea", "kallax", "vinterfint", "sanela", "navlak", "jastuk", "jastučić", "solj", "šolj", "garnitur", "tanjir", "tiganj", "serp", "šerp", "posteljin", "stolic", "fotelj", "orman", "usisivac", "usisivač", "odvlazivac", "odvlaživač", "ovlazivac", "ovlaživač", "fritez", "aparat za kaf", "pegl", "blender", "mikser", "matis", "jysk", "stefantekstil")):
        return 250
    if any(w in txt for w in ("kaf", "secer", "šećer", "ulj", "mlek", "cokolad", "čokolad", "deterdzent", "deterdžent", "brasn", "brašn", "testen", "maxi", "lidl", "idea", "univerexport", "persu", "gomex")):
        return 5
    if any(w in txt for w in ("televizor", "telefon", "laptop", "slusalic", "slušalic", "tastatur", "monitor", "zvucnik", "zvučnik", "punjac", "punjač", "smartwatch", "gigatron", "tehnomanija", "computerland", "atom", "ekupi")):
        return 6
    return None

def _mapiraj_12_soba(txt, trenutna):
    _rez = _pravila_12_soba(txt)
    if _rez is not None:
        try:
            pametni_ucitelj.zapamti_siguran_pogodak(txt, _rez)
        except Exception:
            pass
        return _rez
    try:
        return pametni_ucitelj.predlozi_sobu(txt, trenutna)
    except Exception:
        return trenutna

def odredi_sobu(naziv: str, kategorija: str = "", radnja: str = "", podrazumevana=0) -> int:
    if not je_validan_naziv_za_objavu(naziv):
        return 0
    txt = f" {naziv} {kategorija} {radnja} ".lower()
    if any(w in txt for w in ("aviasales", "avio karta", "avio-karta", "avionska karta", "povratni let")):
        return 0
    return _mapiraj_12_soba(txt, int(podrazumevana or 6))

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
