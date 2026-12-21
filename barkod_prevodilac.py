import json, os, re, urllib.request

RECNIK_FAJL = "barkod_recnik.json"
GENERICKI = {"kucna hemija", "smrznuti proizvodi", "mlecni proizvodi", "bezalkoholna pica", "slatkisi", "grickalice", "pekara", "meso", "voce i povrce", "artikal", "proizvod", "nepoznato"}

def ucitaj_recnik():
    if os.path.exists(RECNIK_FAJL):
        try:
            return json.load(open(RECNIK_FAJL, encoding="utf-8"))
        except Exception:
            pass
    return {}

def sacuvaj_recnik(recnik):
    try:
        json.dump(recnik, open(RECNIK_FAJL, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception:
        pass

def izvuci_lanac_iz_url(url):
    u = str(url).lower()
    mapa = {
        "delhaize": "Maxi", "maxi": "Maxi", "tempo": "Mega Maxi",
        "mercator": "Idea / Roda", "idea": "Idea", "roda": "Roda",
        "lidl": "Lidl", "dis": "DIS", "univerexport": "Univerexport",
        "aman": "Aman", "gomex": "Gomex", "vero": "Super Vero", "metro": "Metro"
    }
    for k, v in mapa.items():
        if k in u:
            return v
    return ""

def prevedi_barkod(ean, naziv="", recnik=None, dozvoli_api=True):
    if recnik is None:
        recnik = ucitaj_recnik()
    cist_ean = re.sub(r"\D", "", str(ean or ""))
    cist_naziv = re.sub(r"\s+", " ", str(naziv or "")).strip()

    if len(cist_ean) >= 8 and len(cist_naziv) >= 6 and cist_naziv.lower() not in GENERICKI and not cist_naziv.isdigit():
        if cist_ean not in recnik:
            recnik[cist_ean] = cist_naziv
        return cist_naziv

    if len(cist_ean) >= 8 and cist_ean in recnik:
        return recnik[cist_ean]

    if dozvoli_api and 8 <= len(cist_ean) <= 14:
        try:
            req = urllib.request.Request(
                f"https://openfoodfacts.org{cist_ean}.json?fields=product_name,brands",
                headers={"User-Agent": "RadarPopustaRS/1.0"}
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                p = data.get("product") or {}
                ime = str(p.get("product_name") or "").strip()
                brend = str(p.get("brands") or "").split(",")[0].strip()
                pun = f"{brend} {ime}".strip() if brend and brend.lower() not in ime.lower() else ime
                if len(pun) >= 6:
                    recnik[cist_ean] = pun
                    return pun
        except Exception:
            pass
    return ""

def je_validan_naziv_za_objavu(naziv):
    n = re.sub(r"\s+", " ", str(naziv or "")).strip()
    if len(n) < 6 or n.isdigit():
        return False
    if n.lower() in GENERICKI:
        return False
    if re.match(r"^(artikal|proizvod|barkod|ean)\s*\d+$", n.lower()):
        return False
    return True
