import unicodedata, re, math, collections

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
    1: "patike trenerka duks sportska oprema bicikl tegovi fitnes trcanje fudbal kosarka tenis ranac planinarenje skije roleri teretana",
    2: "laptop racunar monitor tastatura mis graficka kartica procesor maticna ploca ssd hard disk televizor smart tv telefon mobilni slusalice zvucnik konzola playstation kamera stampac ruter punjac kabl usisivac frizider ves masina mikrotalasna",
    3: "busilica brusilica testera srafilica odvijac cekic kljuc klesta merdevine kosilica trimer za travu prskalica crevo za vodu pumpa za kisnicu karcher metla obujmica nosac tipl sraf torba za alat namestaj krevet ormar sto stolica tepih zavesa posteljina jastuk prekrivac cebe lampa sijalica posudje serpa tiganj tanjir casa escajg",
    4: "auto guma zimske gume letnje gume all season pneumatik felna auto akumulator 12v motorno ulje antifriz brisaci auto kozmetika presvlake za auto",
    5: "hrana kafa caj cokolada keks sok voda mleko jogurt sir meso ulje brasno secer slatkis bombon deterdzent omeksivac prasak za ves toalet papir ubrus",
    6: "pelene kolica za bebe krevetac auto sediste flasica cucla benkica bodic za bebe decija garderoba za bebe",
    7: "igracka lego kocke lutka autic drustvena igra plisana slagalica puzzle trotinet za decu figura",
    8: "avio karta let hotel smestaj apartman putovanje kofer putna torba",
    9: "jakna kaput farmerke pantalone haljina suknja kosulja majica dzemper cipele cizme sandale papuce torba tasna novcanik kais naocare za sunce kupaci kostim pidzama ves carape helanke",
    10: "parfem toaletna voda krema za lice serum sampon regenerator kupka dezodorans sminka karmin maskara puder vitamin suplement protein kreatin omega magnezijum caj za mrsavljenje cetkica za zube trimer za lice trimer za kosu epilator sapun pasta za zube",
    11: "knjiga roman triler enciklopedija recnik strip slikovnica skolski pribor sveska ranac za skolu"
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

def odredi_sobu(naziv, kat="", prod="", trenutna=0):
    nn = _norm(f"{naziv} {kat}")
    pr = _norm(prod)

    if any(w in nn for w in ("trimer za lice", "trimer za kosu", "trimer za bradu", "masinica za sisanje", "epilator", "depilator", "parfem", "edt ", "edp ", "krema", "serum", "sampon", "protein", "kreatin", "vitamin", "suplement", "magnezijum", "omega", "kolagen", "dezodorans", "maskara", "karmin")):
        return 10
    if any(w in nn for w in ("torba za alat", "obujmica", "plafonski nosac", "nosac za", "tipl", "sraf", "busilica", "brusilica", "testera", "srafilica", "odvijac", "makita", "einhell", "dewalt", "prskalica", "karcher", "metla", "akumulatorsk", "18v", "kosilica", "zivu ogradu", "pumpa za kisnicu", "posteljin", "jastuk", "prekrivac", "serpa", "tiganj", "sijalica", "lampa", "stolica", "ormar", "krevet")) or ("bosch" in nn and not any(k in nn for k in ("usisivac", "ves masina", "masina za", "frizider", "mikser", "blender", "pegla", "fen"))):
        return 3
    if any(w in nn for w in ("auto guma", "zimske gume", "letnje gume", "all season", "pneumatik", "auto akumulator", "akumulator 12v", "motorno ulje", "brisaci", "antifriz")) or "autogume" in pr:
        return 4
    if any(w in nn for w in ("televizor", "smart tv", "monitor", "laptop", "tastatura", "graficka", "procesor", "maticna", "ssd ", "pametni sat", "smart watch", "galaxy watch", "iphone", "xiaomi", "playstation", "slusalice", "zvucnik", "punjac", "usisivac", "frizider", "ves masina")):
        return 2
    if any(w in nn for w in ("lego", "igrack", "lutk", "slagalic", "drustvena igr", "plisan", "goodnight meda", "kocke za decu", "puzzle")):
        return 7
    if any(w in nn for w in ("pelen", "kolica za bebe", "auto sedist", "krevetac", "cucl", "flasic", "za bebe", "bebi ")):
        return 6
    if any(w in nn for w in ("avio karta", "beograd (beg)", "povratni let", "hotel", "aranzman", "kofer")) or "aviasales" in pr:
        return 8
    if any(w in nn for w in ("knjig", "roman", "enciklopedij", "slikovnic", "strip ", "sveska", "skolski")) or any(k in pr for k in ("laguna", "vulkan", "delfi")):
        return 11
    if any(w in nn for w in ("cokolad", "cok.", "keks", "kafa", "caj ", "bombon", "slatkis", "sok ", "deterdzent", "omeksivac", "toalet papir")) or "cenoteka" in pr:
        return 5
    if any(w in nn for w in ("patik", "trenerk", "bicikl", "tegov", "fitnes", "skij", "roler")) or any(k in pr for k in ("buzz", "sportvision", "planeta", "djaksport", "intersport")):
        return 1
    if any(w in nn for w in ("haljin", "farmerk", "kaput", "jakn", "kupac", "kosulj", "suknj", "dzemper", "tasn", "torb", "cipel", "cizm", "sandal", "majic", "pantalone")) and "gymbeam" not in pr:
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
    return rez, "Srpski Stemer + TF-IDF"
