import datetime, json, os, re

PRAVILA = {
    271: {
        "poz": [r"\bauto\s*gum[ae]\b", r"\bzimsk[ae]\s*gum[ae]\b", r"\bletnj[ae]\s*gum[ae]\b", r"\ball\s*season\b", r"\bauto\s*akumulator\b", r"\bakumulator\s+za\s+auto\b", r"\bstartni\s+akumulator\b", r"\bpunjac\s+akumulatora\b", r"\bmotorno\s+ulje\b", r"\blanci\s+za\s+sneg\b", r"\bpatosnice\b", r"\bbrisaci\b", r"\bantifriz\b", r"\bkrovni\s+kofer\b", r"\bnosac\s+skija\b", r"\btirendo\b", r"\bkemoimpex\b", r"\bbeoguma\b", r"\bsilux\b"],
        "neg": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"sistem\s+kofera", r"kofer\s+za\s+alat", r"l-boxx", r"xl-boxx", r"pumpa\s+za\s+vodu", r"kosačic", r"kosacic", r"trimer", r"igračk", r"igrack", r"maket", r"bicikl", r"trotinet", r"putni\s+kofer"]
    },
    250: {
        "poz": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"sistem\s+kofera", r"kofer\s+za\s+alat", r"l-boxx", r"xl-boxx", r"set\s+alata", r"gedore", r"baštensk", r"bastensk", r"\bwoby\b", r"\buradi\s+sam\b", r"\bjysk\b", r"\bemmezeta\b", r"\bikea\b", r"dušek", r"dusek", r"posteljin", r"fotelj", r"stolic", r"kosačic", r"kosacic", r"trimer", r"grejalic", r"radijator", r"konvektor", r"klima\s+uređaj", r"klima\s+uredjaj", r"\bbazen\b", r"šerpa", r"serpa", r"tiganj"],
        "neg": [r"auto\s*gum", r"motorno\s+ulje", r"auto\s*sedist", r"auto\s*sedišt", r"putni\s+kofer", r"kofer\s+sa\s+točkić", r"kofer\s+sa\s+tockic"]
    },
    9: {
        "poz": [r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bdukseric", r"\bduks\b", r"nike\s+club", r"\bfarmerk", r"\bpantalon", r"\bjakn", r"\bkaput\b", r"\bdžemper", r"\bdzemper", r"\bkošulj", r"\bkosulj", r"\bsuknj", r"\bhelank", r"\bbralette\b", r"\btorb[ae]\b", r"\branac\b", r"putni\s+kofer", r"kofer\s+sa\s+točkić", r"kofer\s+sa\s+tockic", r"karl\s+lagerfeld", r"tommy\s+hilfiger", r"calvin\s+klein", r"\bguess\b", r"\blacoste\b", r"\blevi'?s\b", r"\breserved\b", r"\bmohito\b", r"\bcropp\b", r"\bsinsay\b"],
        "neg": [r"za\s+lutk", r"igračk", r"igrack", r"pampers", r"pelene", r"ski\s+jakn", r"ski\s+pantalon", r"sistem\s+kofera", r"kofer\s+za\s+alat", r"l-boxx", r"xl-boxx", r"krovni\s+kofer", r"ranac\s+za\s+laptop"]
    },
    4: {
        "poz": [r"kolica\s+za\s+bebe", r"dečija\s+kolica", r"decija\s+kolica", r"auto\s*sedišt", r"auto\s*sedist", r"krevetac", r"hranilica", r"\bdubak\b", r"nosiljka\s+za\s+bebe", r"\bpampers\b", r"\bpelene\b", r"\bmustela\b", r"\bchicco\b", r"\bcybex\b", r"\bmaxi[\s-]cosi\b", r"\baksa\b"],
        "neg": [r"za\s+lutk", r"\bbarbie\b", r"\bplaymobil\b", r"\blego\b", r"igračk", r"igrack"]
    },
    7: {
        "poz": [r"\blego\b", r"igračk", r"igrack", r"\blutk", r"društvena\s+igra", r"drustvena\s+igra", r"plišan", r"plisan", r"\bbarbie\b", r"hot\s+wheels", r"paw\s+patrol", r"\bplaymobil\b", r"\bpertini\b", r"\bsanke\b"],
        "neg": [r"pampers", r"pelene", r"auto\s*sedist", r"auto\s*sedišt"]
    },
    2: {
        "poz": [r"\bpatik", r"\bskij", r"\bpanceric", r"\bsnowboard\b", r"\bsnoubord\b", r"ski\s+jakn", r"ski\s+pantalon", r"ski\s+odel", r"ski\s+kacig", r"ski\s+naocar", r"\bbrile\b", r"aktivni\s+ve[sš]", r"termo\s+ve[sš]", r"\bklizaljk", r"\bbicikl", r"\btrenerk", r"\bdecathlon\b", r"\bbuzz\b", r"sport\s+vision", r"planeta\s+sport", r"đak\s+sport", r"intersport", r"kupać", r"kupac", r"\bšator\b", r"\bsator\b"],
        "neg": [r"za\s+lutk", r"igračk", r"igrack", r"maket", r"\bdukseric", r"\bduks\b", r"nike\s+club", r"\bhaljin", r"\bmajic", r"\bfarmerk"]
    },
    6: {
        "poz": [r"\btelevizor", r"\bsmart\s+tv\b", r"\blaptop\b", r"\bmonitor\b", r"\btelefon", r"\bsmartfon\b", r"\biphone\b", r"\btablet\b", r"\bslušalic", r"\bslusalic", r"konzol", r"\bps5\b", r"usisivač", r"usisivac", r"veš\s+mašin", r"ves\s+masin", r"frižider", r"frizider"],
        "neg": [r"maska\s+za", r"futrola\s+za", r"staklo\s+za", r"igračk", r"igrack", r"bušilic", r"busilic", r"baštensk", r"bastensk", r"sistem\s+kofera", r"kofer\s+za\s+alat", r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bjakn"]
    },
    3: {
        "poz": [r"\bparfem", r"toaletna\s+voda", r"parfemska\s+voda", r"\bšmink", r"\bsmink", r"\bpuder\b", r"\bmaskara\b", r"\bkarmin\b", r"krema\s+za\s+lice", r"serum\s+za\s+lice", r"\bšampon", r"\bsampon", r"\blilly\b", r"\bdm\b", r"\bjasmin\b", r"\bsephora\b"],
        "neg": [r"\bšorc\b", r"\bsorc\b", r"\bpatik", r"bušilic", r"busilic", r"hrana\s+za\s+ps", r"hrana\s+za\s+mač"]
    },
    274: {
        "poz": [r"\bapotek", r"\bbenu\b", r"\bsrbotrade\b", r"la\s+roche", r"\beucerin\b", r"\bbioderma\b", r"\bvichy\b", r"\bcerave\b", r"\bomron\b", r"\bbepanthen\b", r"vitamin", r"suplement", r"\bprotein", r"\bkreatin\b", r"imunitet", r"propolis", r"krema\s+za\s+sunčanje", r"krema\s+za\s+suncanje", r"\bspf\b"],
        "neg": [r"bušilic", r"busilic", r"auto\s*gum", r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bdukseric", r"\bhelank", r"\bbralette\b", r"\bjakn", r"\bpatik"]
    },
    1188: {
        "poz": [r"hrana\s+za\s+ps", r"hrana\s+za\s+mač", r"hrana\s+za\s+mac", r"granule\s+za\s+ps", r"granule\s+za\s+mac", r"posip\s+za\s+mač", r"posip\s+za\s+mac", r"\broyal\s+canin\b", r"\bpedigree\b", r"\bwhiskas\b", r"\bpurina\b", r"\bpet\s+centar\b", r"povodac", r"ogrlica\s+za\s+ps"],
        "neg": [r"igračk\s+za\s+dec", r"pampers", r"pelene"]
    }
}

SEZONSKI_POENI = {
    "zima": {
        2: [r"\bskij", r"\bpanceric", r"\bsnowboard\b", r"\bsnoubord\b", r"ski\s+jakn", r"ski\s+pantalon", r"ski\s+odel", r"ski\s+kacig", r"ski\s+naocar", r"\bbrile\b", r"aktivni\s+ve[sš]", r"termo\s+ve[sš]", r"\bklizaljk"],
        271: [r"\bzimsk[ae]\s*gum[ae]\b", r"\blanci\s+za\s+sneg\b", r"\bantifriz\b", r"\bkrovni\s+kofer\b", r"\bnosac\s+skija\b"],
        250: [r"grejalic", r"radijator", r"konvektor", r"kalorifer", r"kamin"],
        7: [r"\bsanke\b"],
        274: [r"imunitet", r"propolis", r"vitamin\s*d", r"vitamin\s*c"]
    },
    "leto": {
        2: [r"kupać", r"kupac", r"\bbicikl", r"\bšator\b", r"\bsator\b"],
        250: [r"klima\s+uređaj", r"klima\s+uredjaj", r"ventilator", r"\bbazen\b", r"ležalj", r"lezalj", r"suncobran", r"roštilj", r"rostilj"],
        271: [r"\bletnj[ae]\s*gum[ae]\b"],
        274: [r"krema\s+za\s+sunčanje", r"krema\s+za\s+suncanje", r"\bspf\b"]
    }
}

def _ucitaj_naucni():
    if os.path.exists("naucni_model.json"):
        try:
            return json.load(open("naucni_model.json", encoding="utf-8"))
        except Exception:
            pass
    return {"poz": {}, "neg": {}}
def _aktivna_sezona():
    mesec = datetime.date.today().month
    cfg = {"zima_meseci": list((11, 12, 1, 2, 3)), "leto_meseci": list((5, 6, 7, 8))}
    if os.path.exists("sezona.json"):
        try:
            cfg.update(json.load(open("sezona.json", encoding="utf-8")))
        except Exception:
            pass
    if mesec in cfg.get("zima_meseci", []):
        return "zima", cfg.get("aktivna_kampanja", {}).get("reci", [])
    if mesec in cfg.get("leto_meseci", []):
        return "leto", cfg.get("aktivna_kampanja", {}).get("reci", [])
    return "prelaz", cfg.get("aktivna_kampanja", {}).get("reci", [])

def koriguj_sobu(rad, naz, trenutna_soba, trenutna_iko):
    tekst = f"{rad} {naz}".lower()
    norm_t = tekst
    for a, b in (("č","c"),("ć","c"),("ž","z"),("š","s"),("đ","dj")):
        norm_t = norm_t.replace(a, b)
    naucni = _ucitaj_naucni()

    kontradikcija = False
    if trenutna_soba in PRAVILA:
        if any(re.search(pat, tekst) for pat in PRAVILA[trenutna_soba]["neg"]):
            kontradikcija = True
    if any(re.search(rf"\b{re.escape(w)}\b", norm_t) for w in naucni.get("neg", {}).get(str(trenutna_soba), [])):
        kontradikcija = True

    sezona, kampanja_reci = _aktivna_sezona()
    skorovi = {}
    for sid, pr in PRAVILA.items():
        if any(re.search(pat, tekst) for pat in pr["neg"]):
            continue
        if any(re.search(rf"\b{re.escape(w)}\b", norm_t) for w in naucni.get("neg", {}).get(str(sid), [])):
            continue
        poeni = sum(2 for pat in pr["poz"] if re.search(pat, tekst))
        poeni += sum(1 for w in naucni.get("poz", {}).get(str(sid), []) if re.search(rf"\b{re.escape(w)}\b", norm_t))
        if sezona in SEZONSKI_POENI and sid in SEZONSKI_POENI[sezona]:
            poeni += sum(4 for pat in SEZONSKI_POENI[sezona][sid] if re.search(pat, tekst))
        if poeni > 0:
            if any(k.lower() in tekst for k in kampanja_reci):
                poeni += 2
            skorovi[sid] = poeni

    if not skorovi:
        return (250, "🏠") if kontradikcija else (trenutna_soba, trenutna_iko)

    najbolja_soba = max(skorovi, key=skorovi.get)
    if kontradikcija or (najbolja_soba != trenutna_soba and skorovi[najbolja_soba] >= skorovi.get(trenutna_soba, 0) + 2):
        ikone = {271: "🚗", 250: "🏠", 9: "👗", 4: "👶", 7: "🧸", 2: "👟", 6: "💻", 3: "💄", 274: "💊", 1188: "🐾"}
        return najbolja_soba, ikone.get(najbolja_soba, trenutna_iko)

    return trenutna_soba, trenutna_iko

if __name__ == "__main__":
    print("Kofer alat ->", koriguj_sobu("Shoppster", "Bosch Sistem kofera XL-Boxx", 9, "👗"))
    print("Nike haljina ->", koriguj_sobu("Sport Vision", "Nike Sportswear haljina", 2, "👟"))
    print("Nike patike ->", koriguj_sobu("Sport Vision", "Nike Air Max patike", 2, "👟"))

def odredi_sobu(naziv, kat="", prod="", trenutna=0):
    nn = _norm(f"{naziv} {kat}")
    if any(w in nn for w in ("trimer za lice", "trimer za kosu", "trimer za bradu", "masinica za sisanje", "epilator", "depilator")):
        return 10
    if any(w in nn for w in ("obujmica", "plafonski nosac", "nosac za", "tipl", "sraf", "makita", "einhell", "dewalt", "prskalica", "karcher", "metla", "akumulatorsk", "18v")) or ("bosch" in nn and not any(k in nn for k in ("usisivac", "ves masina", "masina za", "frizider", "mikser", "blender", "pegla", "fen"))):
        return 3
    if any(w in nn for w in ("obujmica", "plafonski nosac", "nosac za", "tipl", "sraf", "makita", "einhell", "dewalt", "prskalica", "karcher", "metla", "akumulatorsk", "18v")) or ("bosch" in nn and not any(k in nn for k in ("usisivac", "ves masina", "masina za", "frizider", "mikser", "blender", "pegla", "fen"))):
        return 3
    if any(w in nn for w in ("obujmica", "plafonski nosac", "nosac za", "tipl", "sraf", "makita", "einhell", "dewalt")) or ("bosch" in nn and not any(k in nn for k in ("usisivac", "ves masina", "masina za", "frizider", "mikser", "blender", "pegla", "fen"))):
        return 3
    if any(w in nn for w in ("busilica", "brusilica", "testera", "zivu ogradu", "kosilica", "pumpa za kisnicu", "trimer za travu", "motorni trimer", "srafilica")):
        return 3
    if any(w in nn for w in ("monitor", "laptop", "tastatura", "mis ", "graficka", "procesor", "maticna", "ssd ", "televizor", "smart tv")):
        return 2
    if any(w in nn for w in ("auto guma", "zimske gume", "letnje gume", "all season", "pneumatik", "auto akumulator", "akumulator 12v", "motorno ulje", "brisaci")):
        return 4
    if "akumulator" in nn and not any(a in nn for a in ("auto", "12v", "varta", "bosch s4", "bosch s5", "exide", "topla")):
        return 3
    return _stari_odredi_sobu(naziv, kat, prod, trenutna)
