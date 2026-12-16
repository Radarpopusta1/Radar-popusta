import re

PRAVILA = {
    271: {  # Autodelovi / gume
        "poz": [r"\bauto\s*gum[ae]\b", r"\bzimsk[ae]\s*gum[ae]\b", r"\bletnj[ae]\s*gum[ae]\b", r"\ball\s*season\b", r"\bauto\s*akumulator\b", r"\bakumulator\s+za\s+auto\b", r"\bstartni\s+akumulator\b", r"\bpunjac\s+akumulatora\b", r"\bmotorno\s+ulje\b", r"\blanci\s+za\s+sneg\b", r"\bpatosnice\b", r"\bbrisaci\b", r"\bantifriz\b", r"\btirendo\b", r"\bkemoimpex\b", r"\bbeoguma\b", r"\bsilux\b"],
        "neg": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"pumpa\s+za\s+vodu", r"kosačic", r"kosacic", r"trimer", r"igračk", r"igrack", r"maket", r"bicikl", r"trotinet"]
    },
    250: {  # Dom / Alat / Bašta / Nameštaj
        "poz": [r"bušilic", r"busilic", r"odvrta", r"odvija", r"brusilic", r"testera", r"višenamenski\s+alat", r"visenamenski\s+alat", r"\beinhell\b", r"\bmakita\b", r"\bwoby\b", r"\buradi\s+sam\b", r"\bjysk\b", r"\bemmezeta\b", r"\bikea\b", r"dušek", r"dusek", r"posteljin", r"fotelj", r"stolic", r"kosačic", r"kosacic", r"pumpa\s+za\s+čistu\s+vodu", r"pumpa\s+za\s+cistu\s+vodu"],
        "neg": [r"auto\s*gum", r"motorno\s+ulje", r"auto\s*sedist", r"auto\s*sedišt"]
    },
    4: {    # Bebe i deca (oprema)
        "poz": [r"kolica\s+za\s+bebe", r"dečija\s+kolica", r"decija\s+kolica", r"auto\s*sedišt", r"auto\s*sedist", r"krevetac", r"hranilica", r"\bdubak\b", r"nosiljka\s+za\s+bebe", r"\bpampers\b", r"\bpelene\b", r"\bmustela\b", r"\bchicco\b", r"\bcybex\b", r"\bmaxi[\s-]cosi\b", r"\baksa\b"],
        "neg": [r"za\s+lutk", r"\bbarbie\b", r"\bplaymobil\b", r"\blego\b", r"igračk", r"igrack"]
    },
    7: {    # Igračke
        "poz": [r"\blego\b", r"igračk", r"igrack", r"\blutk", r"društvena\s+igra", r"drustvena\s+igra", r"plišan", r"plisan", r"\bbarbie\b", r"hot\s+wheels", r"paw\s+patrol", r"\bplaymobil\b", r"\bpertini\b"],
        "neg": [r"pampers", r"pelene", r"auto\s*sedist", r"auto\s*sedišt"]
    },
    2: {    # Sport i rekreacija
        "poz": [r"\bpatik", r"\bskij", r"\bpanceric", r"\bsnowboard\b", r"\bbicikl", r"\btrenerk", r"\bproteini\b", r"\bkreatin\b", r"\bgymbeam\b", r"\bdecathlon\b", r"\bbuzz\b", r"sport\s+vision", r"planeta\s+sport", r"đak\s+sport", r"intersport"],
        "neg": [r"za\s+lutk", r"igračk", r"igrack", r"maket"]
    },
    6: {    # Tehnika i elektronika
        "poz": [r"\btelevizor", r"\bsmart\s+tv\b", r"\blaptop\b", r"\bmonitor\b", r"\btelefon", r"\bsmartfon\b", r"\biphone\b", r"\btablet\b", r"\bslušalic", r"\bslusalic", r"konzol", r"\bps5\b", r"usisivač", r"usisivac", r"veš\s+mašin", r"ves\s+masin", r"frižider", r"frizider", r"klima\s+uređaj", r"klima\s+uredjaj"],
        "neg": [r"maska\s+za", r"futrola\s+za", r"staklo\s+za", r"igračk", r"igrack", r"bušilic", r"busilic"]
    },
    274: {  # Apoteke i zdravlje
        "poz": [r"\bapotek", r"\bbenu\b", r"\bsrbotrade\b", r"la\s+roche", r"\beucerin\b", r"\bbioderma\b", r"\bvichy\b", r"\bcerave\b", r"\bomron\b", r"\bbepanthen\b", r"vitamin", r"suplement"],
        "neg": [r"bušilic", r"busilic", r"auto\s*gum"]
    }
}

def koriguj_sobu(rad, naz, trenutna_soba, trenutna_iko):
    tekst = f"{rad} {naz}".lower()
    # 1. Proveri da li trenutna soba ima negativno isključenje (kontradikciju)
    kontradikcija = False
    if trenutna_soba in PRAVILA:
        if any(re.search(pat, tekst) for pat in PRAVILA[trenutna_soba]["neg"]):
            kontradikcija = True

    # 2. Izračunaj skor za svaku sobu
    skorovi = {}
    for sid, pr in PRAVILA.items():
        if any(re.search(pat, tekst) for pat in pr["neg"]):
            continue
        poeni = sum(2 for pat in pr["poz"] if re.search(pat, tekst))
        if poeni > 0:
            skorovi[sid] = poeni

    if not skorovi:
        return (250, "🏠") if kontradikcija else (trenutna_soba, trenutna_iko)

    najbolja_soba = max(skorovi, key=skorovi.get)
    # Prebaci ako je bila kontradikcija ili ako druga soba ima ubedljivo jači naučni skor
    if kontradikcija or (najbolja_soba != trenutna_soba and skorovi[najbolja_soba] >= skorovi.get(trenutna_soba, 0) + 2):
        ikone = {271: "🚗", 250: "🏠", 4: "👶", 7: "🧸", 2: "👟", 6: "💻", 274: "💊"}
        return najbolja_soba, ikone.get(najbolja_soba, trenutna_iko)

    return trenutna_soba, trenutna_iko

if __name__ == "__main__":
    print("Test Bosch busilica ->", koriguj_sobu("Shoppster", "Bosch Akumulatorska bušilica GSR 18V", 271, "🚗"))
    print("Test Zimska guma ->", koriguj_sobu("Shoppster", "Tigar Winter zimska guma 205/55 R16", 271, "🚗"))
