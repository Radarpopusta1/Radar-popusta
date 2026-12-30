# -*- coding: utf-8 -*-
import os
import re
import json
import time

POSLATI_JSON = "poslati_linkovi.json"
REZERVA_JSON = "rezerva_12h.json"
GLAVNE_SOBE = (2, 3, 4, 5, 6, 7, 8, 9, 250, 271, 274, 1188)

def _ucitaj_json(putanja, podrazumevano):
    if os.path.exists(putanja):
        try:
            return json.load(open(putanja, encoding="utf-8"))
        except Exception:
            pass
    return podrazumevano

def _sacuvaj_json(putanja, podaci):
    json.dump(podaci, open(putanja, "w", encoding="utf-8"), ensure_ascii=False)

def _ucitaj_rezervu():
    sad = int(time.time())
    raw = _ucitaj_json(REZERVA_JSON, {})
    if not isinstance(raw, dict):
        return {str(s): [] for s in GLAVNE_SOBE}
    out = {}
    for s in GLAVNE_SOBE:
        lista = [x for x in raw.get(str(s), []) if isinstance(x, dict) and sad - int(x.get("kreirano", 0)) <= 43200]
        out[str(s)] = lista[:15]
    return out

def ocisti_isteklo():
    _sacuvaj_json(REZERVA_JSON, _ucitaj_rezervu())

def norm_kljuc_naslova(tekst):
    cist = re.sub(r"<[^>]+>", "", str(tekst or ""))
    prvi = cist.splitlines()[0] if cist else ""
    prvi = re.sub(r"^[^a-zA-Z0-9čćžšđČĆŽŠĐ]*-?\d+\s*%\s*\|\s*", "", prvi)
    prvi = re.sub(r"\b[A-Z]{1,3}\d{3,6}\b", "", prvi)
    return re.sub(r"[^a-z0-9čćžšđ]+", " ", prvi.lower()).strip()[:34]

def je_poslato_7d(link, tekst):
    sad = int(time.time())
    cl = str(link or "").split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)[:34]
    d = _ucitaj_json(POSLATI_JSON, {})
    if isinstance(d, dict):
        if (cl and sad - int(d.get(f"l:{cl}", 0)) <= 604800) or (len(cn) >= 8 and sad - int(d.get(f"n:{cn}", 0)) <= 604800):
            return True
    elif isinstance(d, list) and ((cl and cl in d) or (len(cn) >= 8 and f"n:{cn}" in d)):
        return True
    return False

def zabelezi_poslato(link, tekst, soba_id):
    sad = int(time.time())
    cl = str(link or "").split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)[:34]
    raw = _ucitaj_json(POSLATI_JSON, {})
    d = raw if isinstance(raw, dict) else {str(k): sad for k in raw}
    if cl:
        d[f"l:{cl}"] = sad
    if len(cn) >= 8:
        d[f"n:{cn}"] = sad
    d = {k: v for k, v in d.items() if sad - int(v or 0) <= 604800}
    _sacuvaj_json(POSLATI_JSON, d)

    rez = _ucitaj_rezervu()
    for s_klj, lista in rez.items():
        rez[s_klj] = [x for x in lista if x.get("kljuc_link") != cl and x.get("kljuc_naslov") != cn]
    _sacuvaj_json(REZERVA_JSON, rez)

def sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika="", skor=0.0):
    sid = int(soba_id or 0)
    if sid not in GLAVNE_SOBE or not link or (sid not in (5, 8, 271) and not slika) or je_poslato_7d(link, tekst):
        return False
    cl = str(link).split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)[:34]
    rez = _ucitaj_rezervu()
    lista = rez.get(str(sid), [])
    if any(x.get("kljuc_link") == cl or (len(cn) >= 8 and x.get("kljuc_naslov") == cn) for x in lista):
        return False
    lista.append({
        "kljuc_link": cl,
        "kljuc_naslov": cn,
        "tekst": str(tekst),
        "link": str(link),
        "slika": str(slika or ""),
        "skor": float(skor or 0),
        "kreirano": int(time.time())
    })
    lista.sort(key=lambda x: (x.get("skor", 0), x.get("kreirano", 0)), reverse=True)
    rez[str(sid)] = lista[:15]
    _sacuvaj_json(REZERVA_JSON, rez)
    return True

def uzmi_iz_rezerve_12h(soba_id):
    sid = int(soba_id or 0)
    rez = _ucitaj_rezervu()
    lista = rez.get(str(sid), [])
    while lista:
        stavka = lista.pop(0)
        rez[str(sid)] = lista
        _sacuvaj_json(REZERVA_JSON, rez)
        if (sid in (5, 8, 271) or stavka.get("slika")) and not je_poslato_7d(stavka.get("link"), stavka.get("tekst")):
            return stavka
    return None

def stanje_rezerve_po_sobi():
    rez = _ucitaj_rezervu()
    return {s: len(rez.get(str(s), [])) for s in GLAVNE_SOBE}
