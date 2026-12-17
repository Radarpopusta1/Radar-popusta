import json, os, re
from collections import Counter, defaultdict

SIDRA = {
    271: ["auto guma", "zimske gume", "letnje gume", "motorno ulje", "auto akumulator", "brisaci", "antifriz", "patosnice", "lanci za sneg", "krovni kofer"],
    250: ["busilica", "odvrtac", "odvijac", "brusilica", "testera", "sistem kofera", "kofer za alat", "bastenski", "kosacica", "trimer", "dusek", "posteljina", "fotelja", "grejalica", "radijator", "serpa", "tiganj"],
    9:   ["sorc", "haljina", "majica", "dukserica", "duks", "nike club", "farmerke", "pantalone", "jakna", "kaput", "dzemper", "kosulja", "suknja", "helanke", "torba", "ranac", "putni kofer"],
    4:   ["kolica za bebe", "auto sediste", "krevetac", "hranilica", "dubak", "pelene", "pampers", "skafander za bebe"],
    7:   ["lego", "igracka", "lutka", "drustvena igra", "plisana", "barbie", "hot wheels", "playmobil", "sanke"],
    2:   ["patike", "skije", "pancerice", "snowboard", "ski jakna", "brile", "bicikl", "trenerka", "kupaci", "sator"],
    6:   ["televizor", "smart tv", "laptop", "monitor", "telefon", "smartfon", "iphone", "tablet", "slusalice", "usisivac", "ves masina", "frizider"],
    3:   ["parfem", "toaletna voda", "sminka", "puder", "maskara", "karmin", "krema za lice", "serum", "sampon"],
    274: ["apoteka", "vitamin", "suplement", "protein", "kreatin", "imunitet", "propolis", "spf", "krema za suncanje"],
    1188:["hrana za pse", "hrana za macke", "granule", "posip za macke", "royal canin", "whiskas", "purina", "povodac"]
}

STOP = {
    "za", "od", "sa", "na", "u", "i", "ili", "bez", "pro", "max", "plus", "mini", "set", "novo", "akcija", "cena", "rsd", "din", "kom",
    "zenski", "muski", "deciji", "crni", "beli", "plavi", "crveni", "sivi", "zeleni", "roze",
    "nike", "adidas", "puma", "reebok", "under", "armour", "boss", "guess", "tommy", "hilfiger", "calvin", "klein",
    "bosch", "einhell", "makita", "karcher", "black", "decker", "dyson", "rowenta", "tefal", "gorenje", "beko", "tesla", "xiaomi", "philips", "samsung", "sony"
}

def norm(t):
    t = str(t).lower()
    for a, b in (("č","c"),("ć","c"),("ž","z"),("š","s"),("đ","dj")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()

def izgradi_model():
    stavke = json.load(open("radar_indeks.json", encoding="utf-8")) if os.path.exists("radar_indeks.json") else []
    po_sobi, ukupno = defaultdict(Counter), Counter()
    for it in stavke:
        nt = norm(str(it.get("p", "")) + " " + str(it.get("n", "")))
        sid = next((k for k, v in SIDRA.items() if any(s in nt for s in v)), None)
        if sid:
            for w in set(x for x in re.findall(r"[a-z]{4,}", nt) if x not in STOP):
                po_sobi[sid][w] += 1
                ukupno[w] += 1
    poz = {str(s): [w for w, c in cnt.most_common(60) if c >= 2 and c / max(1, ukupno[w]) >= 0.85][:35] for s, cnt in po_sobi.items()}
    neg = {str(s): sorted({w for ds, j in poz.items() if int(ds) != s for w in j[:15] if w not in poz.get(str(s), [])})[:45] for s in SIDRA}
    json.dump({"poz": poz, "neg": neg}, open("naucni_model.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[OK] Izgradjen naucni_model.json iz", len(stavke), "artikala bez brend-pristrasnosti!")

if __name__ == "__main__":
    izgradi_model()
