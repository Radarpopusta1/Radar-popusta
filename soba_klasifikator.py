import datetime, json, os, re

PRAVILA = {
    271: {  # Autodelovi / gume / zimska auto oprema
        "poz": [r"\bauto\s*gum[ae]\b", r"\bzimsk[ae]\s*gum[ae]\b", r"\bletnj[ae]\s*gum[ae]\b", r"\ball\s*season\b", r"\bauto\s*akumulator\b", r"\bakumulator\s+za\s+auto\b", r"\bstartni\s+akumulator\b", r"\bpunjac\s+akumulatora\b", r"\bmotorno\s+ulje\b", r"\blanci\s+za\s+sneg\b", r"\bpatosnice\b", r"\bbrisaci\b", r"\bantifriz\b", r"\bodmrzivac\b", r"\bstrugac\s+leda\b", r"\bkrovni\s+kofer\b", r"\bnosac\s+skija\b", r"\btirendo\b", r"\bkemoimpex\b", r"\bbeoguma\b", r"\bsilux\b"],
        "neg": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"pumpa\s+za\s+vodu", r"kosačic", r"kosacic", r"trimer", r"igračk", r"igrack", r"maket", r"bicikl", r"trotinet"]
    },
    250: {  # Dom / Alati / Bašta / Nameštaj
        "poz": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"baštensk", r"bastensk", r"\beinhell\b", r"\bmakita\b", r"\bwoby\b", r"\buradi\s+sam\b", r"\bjysk\b", r"\bemmezeta\b", r"\bikea\b", r"dušek", r"dusek", r"posteljin", r"fotelj", r"stolic", r"kosačic", r"kosacic", r"pumpa\s+za\s+čistu\s+vodu", r"pumpa\s+za\s+cistu\s+vodu", r"grejalic", r"radijator", r"konvektor", r"kalorifer", r"kamin", r"klima\s+uređaj", r"klima\s+uredjaj", r"ventilator", r"\bbazen\b", r"ležalj", r"lezalj", r"suncobran", r"roštilj", r"rostilj"],
        "neg": [r"auto\s*gum", r"motorno\s+ulje", r"auto\s*sedist", r"auto\s*sedišt"]
    },
    9: {    # Odeća / Moda
        "poz": [r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bdukseric", r"\bduks\b", r"\bfarmerk", r"\bpantalon", r"\bjakn", r"\bkaput\b", r"\bdžemper", r"\bdzemper", r"\bkošulj", r"\bkosulj", r"\bsuknj", r"\bhelank", r"\bbralette\b", r"karl\s+lagerfeld", r"tommy\s+hilfiger", r"calvin\s+klein", r"\bguess\b", r"\blacoste\b", r"\blevi'?s\b", r"\breserved\b", r"\bmohito\b", r"\bcropp\b", r"\bsinsay\b"],
        "neg": [r"za\s+lutk", r"igračk", r"igrack", r"pampers", r"pelene", r"ski\s+jakn", r"ski\s+pantalon"]
    },
    4: {    # Bebe i deca (oprema)
        "poz": [r"kolica\s+za\s+bebe", r"dečija\s+kolica", r"decija\s+kolica", r"auto\s*sedišt", r"auto\s*sedist", r"krevetac", r"hranilica", r"\bdubak\b", r"nosiljka\s+za\s+bebe", r"skafander\s+za\s+beb", r"zimska\s+vreća\s+za\s+kolica", r"\bpampers\b", r"\bpelene\b", r"\bmustela\b", r"\bchicco\b", r"\bcybex\b", r"\bmaxi[\s-]cosi\b", r"\baksa\b"],
        "neg": [r"za\s+lutk", r"\bbarbie\b", r"\bplaymobil\b", r"\blego\b", r"igračk", r"igrack"]
    },
    7: {    # Igračke / Sanke
        "poz": [r"\blego\b", r"igračk", r"igrack", r"\blutk", r"društvena\s+igra", r"drustvena\s+igra", r"plišan", r"plisan", r"\bbarbie\b", r"hot\s+wheels", r"paw\s+patrol", r"\bplaymobil\b", r"\bpertini\b", r"\bsanke\b", r"klisko\s+za\s+sneg"],
        "neg": [r"pampers", r"pelene", r"auto\s*sedist", r"auto\s*sedišt"]
    },
    2: {    # Sport i rekreacija
        "poz": [r"\bpatik", r"\bskij", r"\bpanceric", r"\bsnowboard\b", r"\bsnoubord\b", r"ski\s+jakn", r"ski\s+pantalon", r"ski\s+odel", r"ski\s+kacig", r"ski\s+naocar", r"ski\s+stap", r"ski\s+rukavic", r"\bbrile\b", r"aktivni\s+ve[sš]", r"termo\s+ve[sš]", r"\bklizaljk", r"\bbicikl", r"\btrenerk", r"\bdecathlon\b", r"\bbuzz\b", r"sport\s+vision", r"planeta\s+sport", r"đak\s+sport", r"intersport", r"kupać", r"kupac", r"\bšator\b", r"\bsator\b", r"\bsup\s+dask"],
        "neg": [r"za\s+lutk", r"igračk", r"igrack", r"maket"]
    },
    6: {    # Tehnika i elektronika
        "poz": [r"\btelevizor", r"\bsmart\s+tv\b", r"\blaptop\b", r"\bmonitor\b", r"\btelefon", r"\bsmartfon\b", r"\biphone\b", r"\btablet\b", r"\bslušalic", r"\bslusalic", r"konzol", r"\bps5\b", r"usisivač", r"usisivac", r"veš\s+mašin", r"ves\s+masin", r"frižider", r"frizider"],
        "neg": [r"maska\s+za", r"futrola\s+za", r"staklo\s+za", r"igračk", r"igrack", r"bušilic", r"busilic", r"baštensk", r"bastensk", r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bjakn"]
    },
    274: {  # Apoteke i zdravlje
        "poz": [r"\bapotek", r"\bbenu\b", r"\bsrbotrade\b", r"la\s+roche", r"\beucerin\b", r"\bbioderma\b", r"\bvichy\b", r"\bcerave\b", r"\bomron\b", r"\bbepanthen\b", r"vitamin", r"suplement", r"\bprotein", r"\bkreatin\b", r"imunitet", r"propolis", r"krema\s+za\s+sunčanje", r"krema\s+za\s+suncanje", r"\bspf\b"],
        "neg": [r"bušilic", r"busilic", r"auto\s*gum", r"\bšorc\b", r"\bsorc\b", r"\bhaljin", r"\bmajic", r"\bdukseric", r"\bhelank", r"\bbralette\b", r"\bjakn", r"\bpatik"]
    }
}

SEZONSKI_POENI = {
    "zima": {
        2: [r"\bskij", r"\bpanceric", r"\bsnowboard\b", r"\bsnoubord\b", r"ski\s+jakn", r"ski\s+pantalon", r"ski\s+odel", r"ski\s+kacig", r"ski\s+naocar", r"ski\s+stap", r"ski\s+rukavic", r"\bbrile\b", r"aktivni\s+ve[sš]", r"termo\s+ve[sš]", r"\bklizaljk"],
        271: [r"\bzimsk[ae]\s*gum[ae]\b", r"\blanci\s+za\s+sneg\b", r"\bantifriz\b", r"\bodmrzivac\b", r"\bkrovni\s+kofer\b", r"\bnosac\s+skija\b"],
        250: [r"grejalic", r"radijator", r"konvektor", r"kalorifer", r"kamin"],
        7: [r"\bsanke\b", r"klisko\s+za\s+sneg"],
        274: [r"imunitet", r"propolis", r"vitamin\s*d", r"vitamin\s*c"]
    },
    "leto": {
        2: [r"kupać", r"kupac", r"\bbicikl", r"\bšator\b", r"\bsator\b", r"\bsup\s+dask"],
        250: [r"klima\s+uređaj", r"klima\s+uredjaj", r"ventilator", r"\bbazen\b", r"ležalj", r"lezalj", r"suncobran", r"roštilj", r"rostilj"],
        271: [r"\bletnj[ae]\s*gum[ae]\b"],
        274: [r"krema\s+za\s+sunčanje", r"krema\s+za\s+suncanje", r"\bspf\b"]
    }
}

def _aktivna_sezona():
    mesec = datetime.date.today().month
    cfg = {"zima_meseci": [11, 12, 1, 2, 3], "leto_meseci": [5, 6, 7, 8]}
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
    kontradikcija = False
    if trenutna_soba in PRAVILA:
        if any(re.search(pat, tekst) for pat in PRAVILA[trenutna_soba]["neg"]):
            kontradikcija = True

    sezona, kampanja_reci = _aktivna_sezona()
    skorovi = {}
    for sid, pr in PRAVILA.items():
        if any(re.search(pat, tekst) for pat in pr["neg"]):
            continue
        poeni = sum(2 for pat in pr["poz"] if re.search(pat, tekst))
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
        ikone = {271: "🚗", 250: "🏠", 9: "👗", 4: "👶", 7: "🧸", 2: "👟", 6: "💻", 274: "💊"}
        return najbolja_soba, ikone.get(najbolja_soba, trenutna_iko)

    return trenutna_soba, trenutna_iko

if __name__ == "__main__":
    print("GymBeam sorc ->", koriguj_sobu("GymBeam", "Ženski šorc ULTRA 2in1", 274, "💊"))
    print("Bosch bastenski ->", koriguj_sobu("Shoppster", "Bosch Baštenski usisivač", 6, "💻"))
    print("Karl Lagerfeld sorc ->", koriguj_sobu("Shoppster", "Karl Lagerfeld Ženski šorc", 6, "💻"))
