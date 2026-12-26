import json, os, re, urllib.request

RECNIK_FAJL = "barkod_recnik.json"
GENERICKI = {
    "kucna hemija", "kućna hemija", "smrznuti proizvodi", "mlecni proizvodi",
    "mlečni proizvodi", "bezalkoholna pica", "bezalkoholna pića", "slatkisi",
    "slatkiši", "grickalice", "pekara", "meso", "voce i povrce", "voće i povrće",
    "artikal", "proizvod", "nepoznato", "hleb i peciva", "meso i riba",
    "osnovne zivotne namirnice", "osnovne životne namirnice", "ostalo"
}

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

def _pretrazi_eponuda_ean(cist_ean):
    try:
        from curl_cffi import requests as _c_ean
        s = chr(47)
        url = f"https:{s}{s}eponuda.com{s}uporedicene?ep={cist_ean}"
        r = _c_ean.get(url, impersonate="chrome", timeout=6)
        if r.status_code == 200 and len(r.text) > 5000:
            for m in re.finditer(r'''<a[^>]+href=['"]([^'"]+)['"][^>]*>(.*?)</a>''', r.text, re.S | re.I):
                hr_ep = m.group(1).lower()
                if hr_ep.endswith("-cene") or hr_ep.endswith("-cene/") or "/kategorij" in hr_ep:
                    continue
                t = re.sub(r"<[^>]+>", " ", m.group(2))
                t = re.sub(r"\s+", " ", t).strip()
                if len(t) >= 8 and len(t.split()) >= 2 and re.search(r"\d", t) and je_validan_naziv_za_objavu(t):
                    return t[:120]
    except Exception:
        pass
    return ""

def prevedi_barkod(ean, naziv="", recnik=None, dozvoli_api=True):
    if recnik is None:
        recnik = ucitaj_recnik()
    cist_ean = re.sub(r"\D", "", str(ean or ""))
    cist_naziv = re.sub(r"\s+", " ", str(naziv or "")).strip()

    if len(cist_ean) >= 8 and je_validan_naziv_za_objavu(cist_naziv):
        if cist_ean not in recnik:
            recnik[cist_ean] = cist_naziv
        return cist_naziv

    if len(cist_ean) >= 8 and cist_ean in recnik:
        return recnik[cist_ean]

    if dozvoli_api and 8 <= len(cist_ean) <= 14:
        try:
            s = chr(47)
            api_u = f"https:{s}{s}world.openfoodfacts.org{s}api{s}v2{s}product{s}{cist_ean}.json?fields=product_name,brands"
            req = urllib.request.Request(api_u, headers={"User-Agent": "RadarPopustaRS/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                p = data.get("product") or {}
                ime = str(p.get("product_name") or "").strip()
                brend = str(p.get("brands") or "").split(",")[0].strip()
                pun = f"{brend} {ime}".strip() if brend and brend.lower() not in ime.lower() else ime
                if len(pun) >= 6 and je_validan_naziv_za_objavu(pun):
                    recnik[cist_ean] = pun[:120]
                    return recnik[cist_ean]
        except Exception:
            pass

        ep_naz = _pretrazi_eponuda_ean(cist_ean)
        if ep_naz:
            recnik[cist_ean] = ep_naz
            return ep_naz

    return ""

def je_validan_naziv_za_objavu(naziv):
    n = re.sub(r"\s+", " ", str(naziv or "")).strip()
    nl = n.lower()
    if len(n) < 6 or n.isdigit():
        return False
    if nl in GENERICKI or any(g in nl for g in ("ценовници", "cenovnici proizvoda", "према пр")):
        return False
    if any(nl.startswith(g) and len(nl) <= len(g) + 18 for g in GENERICKI):
        return False
    if re.match(r"^(artikal|proizvod|barkod|ean)\s*\d+$", nl):
        return False
    return True


def dopuni_recnik_iz_baze(baza_dict):
    rec = ucitaj_recnik()
    dodato = 0
    for k, v in (baza_dict or {}).items():
        if not isinstance(v, dict):
            continue
        naz = re.sub(r"\s+", " ", str(v.get("naziv") or "")).strip()
        ean = re.sub(r"\D", "", str(v.get("ean") or v.get("barkod") or ""))
        if not (8 <= len(ean) <= 14):
            m13 = re.search(r"\b(\d{13})\b", f"{k} {naz}")
            ean = m13.group(1) if m13 else ""
        if 8 <= len(ean) <= 14 and ean not in rec and je_validan_naziv_za_objavu(naz):
            rec[ean] = naz[:120]
            dodato += 1
    if dodato > 0:
        sacuvaj_recnik(rec)
    return dodato
