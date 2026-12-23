import unicodedata, re, math, collections, statistics, time

def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")

def _stem_sr(w):
    if len(w) <= 3:
        return w
    for suf in ("ovima", "evima", "ama", "ima", "ovi", "evi", "oga", "emu", "ih", "im", "om", "em", "oj", "a", "e", "i", "o", "u"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w

def _tokeni(txt):
    raw = re.findall(r"[a-z0-9]{2,}", _norm(txt))
    w = [_stem_sr(x) for x in raw]
    return w + [f"{w[i]}_{w[i+1]}" for i in range(len(w)-1)]

KORPUS_SOBA = {
    2: "patike trenerka duks sportska oprema bicikl tegovi fitnes trcanje fudbal kosarka tenis ranac planinarenje skije roleri teretana",
    3: "parfem toaletna voda krema za lice serum sampon regenerator kupka dezodorans sminka karmin maskara puder vitamin suplement protein kreatin omega magnezijum caj za mrsavljenje cetkica za zube trimer za lice trimer za kosu epilator sapun pasta za zube",
    4: "pelene kolica za bebe krevetac auto sediste flasica cucla benkica bodic za bebe decija garderoba za bebe",
    5: "hrana kafa caj cokolada keks sok voda mleko jogurt sir meso ulje brasno secer slatkis bombon deterdzent omeksivac prasak za ves toalet papir ubrus",
    6: "laptop racunar monitor tastatura mis graficka kartica procesor maticna ploca ssd hard disk televizor smart tv telefon mobilni slusalice zvucnik konzola playstation kamera stampac ruter punjac kabl usisivac frizider ves masina mikrotalasna",
    7: "igracka lego kocke lutka autic drustvena igra plisana slagalica puzzle trotinet za decu figura",
    8: "avio karta let hotel smestaj apartman putovanje kofer putna torba",
    9: "jakna kaput farmerke pantalone haljina suknja kosulja majica dzemper cipele cizme sandale papuce torba tasna novcanik kais naocare za sunce kupaci kostim pidzama ves carape helanke",
    250: "namestaj krevet ormar sto stolica tepih zavesa posteljina jastuk prekrivac cebe lampa sijalica posudje serpa tiganj tanjir casa escajg",
    271: "knjiga roman triler enciklopedija recnik strip slikovnica skolski pribor sveska ranac za skolu",
    274: "auto guma zimske gume letnje gume all season pneumatik felna auto akumulator 12v motorno ulje antifriz brisaci auto kozmetika presvlake za auto",
    1188: "busilica brusilica testera srafilica odvijac cekic kljuc klesta merdevine kosilica trimer za travu prskalica crevo za vodu pumpa za kisnicu karcher metla obujmica nosac tipl sraf torba za alat kutija za alat"
}

_DOC_TOKENS = {s: collections.Counter(_tokeni(t)) for s, t in KORPUS_SOBA.items()}
_N_DOCS = len(_DOC_TOKENS)
_DF = collections.Counter(tok for cnt in _DOC_TOKENS.values() for tok in cnt)
_IDF = {tok: math.log((_N_DOCS + 1) / (df + 1)) + 1.0 for tok, df in _DF.items()}

def _tfidf_vec(cnt):
    vec = {tok: tf * _IDF[tok] for tok, tf in cnt.items() if tok in _IDF}
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {tok: v / norm for tok, v in vec.items()}

_SOBA_VECS = {s: _tfidf_vec(cnt) for s, cnt in _DOC_TOKENS.items()}


POZNATI_BRENDOVI = {
    "miele", "vivax", "alpha", "bauer", "sencor", "anker", "baseus", "ugreen", "delonghi", "krups", "nespresso", "nutribullet", "bebelac", "aptamil", "hipp", "violeta", "ariel", "persil", "finish", "fairy", "jacobs", "nescafe", "grand", "doncafe", "milka", "lindt", "ferrero", "lego", "playmobil", "intex", "bestway", "yisk", "jysk", "ikea", "bosch", "makita", "dewalt", "black+decker", "black & decker", "einhell", "villager", "iskra", "womax", "metabo", "hikoki", "karcher", "knipex", "wera", "stanley", "ferm", "parkside", "fieldmann", "gardena", "husqvarna", "stihl",
    "nike", "adidas", "puma", "asics", "reebok", "new balance", "converse", "vans", "skechers", "under armour", "salomon", "columbia", "the north face", "jack wolfskin", "kappa", "lotto", "umbro", "hummel", "champion", "fila", "joma", "mizuno",
    "samsung", "apple", "iphone", "ipad", "macbook", "sony", "lg", "xiaomi", "huawei", "honor", "lenovo", "hp", "dell", "asus", "acer", "msi", "philips", "tefal", "rowenta", "braun", "dyson", "gorenje", "beko", "whirlpool", "electrolux", "candy", "hisense", "vox", "tesla", "jbl", "logitech", "razer", "hyperx", "tp-link", "garmin", "canon", "nikon",
    "dior", "chanel", "versace", "armani", "hugo boss", "calvin klein", "paco rabanne", "carolina herrera", "ysl", "yves saint laurent", "lancome", "guerlain", "bvlgari", "tom ford", "burberry", "givenchy", "kenzo", "dolce", "nivea", "loreal", "l'oreal", "garnier", "vichy", "la roche", "eucerin", "bioderma", "cerave", "maybelline", "max factor",
    "gymbeam", "optimum nutrition", "myprotein", "biotech", "scitec", "doppelherz", "solgar", "natural wealth", "jamieson", "terranova",
    "chicco", "pampers", "avent", "tommee tippee", "cybex", "maxi-cosi", "kinderkraft", "peg perego", "lego", "mattel", "barbie", "hot wheels", "fisher-price", "playmobil", "ravensburger",
    "zara", "mango", "reserved", "mohito", "cropp", "sinsay", "guess", "tommy hilfiger", "lacoste", "levis", "levi's", "diesel", "replay", "superdry", "timberland", "geox", "ecco", "clarks", "pandora", "swarovski", "casio", "fossil", "seiko", "tissot",
    "michelin", "continental", "goodyear", "dunlop", "bridgestone", "pirelli", "hankook", "nokian", "sava", "tigar", "fulda", "barum", "varta", "exide", "osram", "castrol", "mobil", "motul", "liquimoly", "liqui moly"
}

def proveri_kvalitet_brenda(naziv, cena_akcija, cena_stara, soba_id):
    try:
        c = float(cena_akcija or 0)
        s = float(cena_stara or 0)
        sid = int(soba_id or 0)
    except Exception:
        return True, "OK"
    if sid in (5, 8, 271):
        return True, "Dozvoljeno bez brenda"
    nn = str(naziv or "").lower()
    ima_brend = any(b in nn for b in POZNATI_BRENDOVI)
    if ima_brend:
        return True, "Poznat brend"
    pop = ((s - c) / s) * 100.0 if s > c > 0 else 0.0
    if sid == 274:
        return (c >= 1500 and pop >= 20.0), "Auto no-name min 1500 RSD"
    if sid == 250:
        return (c >= 4500 and pop >= 25.0), "Kuca no-name min 4500 RSD"
    if c >= 8000 and pop >= 30.0:
        return True, "Skuplji specijalizovani artikal >= 8000 RSD"
    return False, f"BLOK NO-NAME (soba {sid}, cena {int(c)} RSD)"

def proveri_realni_popust(naziv, cena_akcija, cena_stara, cena_eponuda=0, bn=None, soba_id=0):
    sid = int(soba_id or 0)
    if sid in (8, 274):
        return True, "Izuzeta soba (stabilizovan raspon cena)"
    c = float(cena_akcija or 0)
    s = float(cena_stara or 0)
    ep = float(cena_eponuda or 0)
    if c <= 0:
        return False, "Neispravna cena"
    nivo = "NIVO 2 (Affiliate akcija)"
    if ep > 0:
        if c > ep * 1.04:
            return False, f"NIVO 3 BLOK: Skuplje od MIN(ePonude) preko +4% ({int(c)} vs {int(ep)})"
        if c <= ep * 1.02:
            nivo = "NIVO 1 (Top ponuda • Ispod tržišnog proseka <= MIN ePonude +2%)"
        elif s <= c and c <= ep * 0.96:
            nivo = "NIVO 1 (Realno jeftinije od ePonude >=4%)"
    if isinstance(bn, dict):
        klj = "_med30_" + re.sub(r"[^a-z0-9]", "", _norm(naziv))[:36]
        sad = time.time()
        ist = [x for x in (bn.get(klj) or []) if isinstance(x, dict) and sad - float(x.get("ts", 0)) <= 2592000]
        cene_30d = [float(x["c"]) for x in ist if float(x.get("c", 0)) > 0]
        prag_med = 0.95 if sid in (5, 750) else 0.96
        if len(cene_30d) >= 3:
            med30 = statistics.median(cene_30d)
            if c > med30 * prag_med:
                ist.append({"ts": int(sad), "c": c})
                bn[klj] = ist[-30:]
                return False, f"Nije realno jeftinije od 30d medijane ({int(c)} vs med {int(med30)})"
        ist.append({"ts": int(sad), "c": c})
        bn[klj] = ist[-30:]
    return True, nivo

def odredi_sobu(naziv, kat="", prod="", trenutna=0):
    t = ' '.join(str(x) for x in locals().values() if isinstance(x, str)).lower()
    if any(g in t for g in ("guma ", "gume ", "pneumatik", "/70r", "/65r", "/60r", "/55r", "/50r", " 70r", " 65r", " 60r", " 55r", " 50r", "r14", "r15", "r16", "r17", "r18", "r19", "r20", "r22", "r24", "continental", "michelin", "bridgestone", "goodyear", "dunlop", "pirelli", "hankook", "tigar", "sava ", "fulda", "nokian", "lassa", "ratkapn", "brisac", "brisač", "akumulator", "motorno ulje", "gorivo", "auto oprema", "auto delovi")):
        return 274
    if any(s in t for s in ("nike", "adidas", "new balance", "ellesse", "north face", "under armour", "columbia", "puma", "asics", "salomon", "reebok", "converse", "skechers", "hoodie", "duks", "jakna", "trenerk", "patik", "vomero", "nike pegasus", "pegasus ", "trail", "kopačk", "kopack", "sportska obuća", "sportska odeća")):
        return 2
    if any(e in t for e in ("samsung", "galaxy", "iphone", "apple", "ipad", "tablet", "honor", "xiaomi", "lenovo", "šporet", "sporet", "gorenje", "beko", "bosch", "alfa plam", "frižider", "frizider", "veš mašin", "ves masin", "sudomašin", "sudomasin", "televizor", "smart tv", "laptop", "monitor", "telefon", "bela tehnika", "mali kućni aparati")):
        return 6
    if any(k in t for k in ("lavazza", "nespresso", "dolce gusto", "a modo mio", "kafa ", "kafe ", "espresso", "ronnefeldt", "caj ", "čaj ", "maslinovo ulje", "med ", "cokolada", "čokolada", "gusto", "hrana i piće")):
        return 5
    if any(z in t for z in ("kapsul", "kalijum", "magnezijum", "vitamin", "multicomplex", "omega", "cink", "selen", "probiotik", "gymbeam", "apoteka", "protein", "kreatin", "bivits", "suplement", "zdravlje")):
        return 750
    if any(l in t for l in ("garnier", "nivea", "loreal", "l'oreal", "vichy", "eucerin", "bioderma", "la roche", "krema ", "serum ", "hidratantn", "parfem", "parfum", "toaletna voda", "sampon", "šampon", "collistar", "nega ", "kozmetika")):
        return 9

    nn = _norm(f"{naziv} {kat}")
    pr = _norm(prod)

    if any(w in nn for w in ("trimer za lice", "trimer za kosu", "trimer za bradu", "masinica za sisanje", "epilator", "depilator", "parfem", "edt ", "edp ", "krema", "serum", "sampon", "protein", "kreatin", "vitamin", "suplement", "magnezijum", "omega", "kolagen", "dezodorans", "maskara", "karmin")) or any(k in pr for k in ("jasmin", "lilly", "benu", "srbotrade")):
        return 3
    if any(w in nn for w in ("torba za alat", "kutija za alat", "obujmica", "plafonski nosac", "nosac za", "tipl", "sraf", "busilica", "brusilica", "testera", "srafilica", "odvijac", "makita", "einhell", "dewalt", "prskalica", "karcher", "metla", "akumulatorsk", "18v", "kosilica", "zivu ogradu", "pumpa za kisnicu")) or ("bosch" in nn and not any(k in nn for k in ("usisivac", "ves masina", "masina za", "frizider", "mikser", "blender", "pegla", "fen"))):
        return 1188
    if any(w in nn for w in ("auto guma", "zimske gume", "letnje gume", "all season", "pneumatik", "auto akumulator", "akumulator 12v", "motorno ulje", "brisaci", "antifriz")) or "autogume" in pr:
        return 274
    if any(w in nn for w in ("televizor", "smart tv", "monitor", "laptop", "tastatura", "graficka", "procesor", "maticna", "ssd ", "pametni sat", "smart watch", "galaxy watch", "iphone", "xiaomi", "playstation", "slusalice", "zvucnik", "punjac", "usisivac", "frizider", "ves masina")):
        return 6
    if any(w in nn for w in ("lego", "igrack", "lutk", "slagalic", "drustvena igr", "plisan", "goodnight meda", "kocke za decu", "puzzle")):
        return 7
    if any(w in nn for w in ("pelen", "kolica za bebe", "auto sedist", "krevetac", "cucl", "flasic", "za bebe", "bebi ")):
        return 4
    if any(w in nn for w in ("avio karta", "beograd (beg)", "povratni let", "hotel", "aranzman", "kofer")) or "aviasales" in pr:
        return 8
    if any(w in nn for w in ("knjig", "roman", "enciklopedij", "slikovnic", "strip ", "sveska", "skolski")) or any(k in pr for k in ("laguna", "vulkan", "delfi")):
        return 271
    if any(w in nn for w in ("cokolad", "cok.", "keks", "kafa", "caj ", "bombon", "slatkis", "sok ", "deterdzent", "omeksivac", "toalet papir")) or "cenoteka" in pr:
        return 5
    if any(w in nn for w in ("posteljin", "jastuk", "prekrivac", "serpa", "tiganj", "sijalica", "lampa", "stolica", "ormar", "krevet")) or any(k in pr for k in ("ikea", "jysk", "emmezeta")):
        return 250
    if any(w in nn for w in ("patik", "trenerk", "bicikl", "tegov", "fitnes", "skij", "roler")) or any(k in pr for k in ("buzz", "sportvision", "planeta", "djaksport", "intersport")):
        return 2
    if any(w in nn for w in ("kombinezon", "helank", "sorc", "majic", "duks", "trenerk", "grudnjak", "carap", "haljin", "farmerk", "kaput", "jakn", "kupac", "kosulj", "suknj", "dzemper", "tasn", "torb", "cipel", "cizm", "sandal", "majic", "pantalone")) and "gymbeam" not in pr:
        return 9
    if "gymbeam" in pr and any(w in nn for w in ("helank", "majic", "sorts", "duks", "trenerk", "grudnjak", "carap")):
        return 9

    qvec = _tfidf_vec(collections.Counter(_tokeni(nn)))
    if not qvec:
        return 0
    best_s, best_sim = 0, 0.0
    for s, svec in _SOBA_VECS.items():
        sim = sum(v * svec.get(tok, 0.0) for tok, v in qvec.items())
        if sim > best_sim:
            best_sim, best_s = sim, s
    return best_s if best_sim >= 0.05 else 0

def koriguj_sobu(kat, naziv, trenutna_soba=0, prod=""):
    nova = odredi_sobu(naziv, kat, prod, 0)
    rez = int(nova) if int(nova) > 0 else int(trenutna_soba or 0)
    return rez, "Pravi Telegram ID + 30d Medijana + Hrana mamac"
