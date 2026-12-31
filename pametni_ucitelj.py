# -*- coding: utf-8 -*-
import atexit, json, os, re

MEMORIJA_FAJL = "naucena_memorija.json"
_KES = None
_PRLJAVO = False

def _ucitaj():
    global _KES
    if _KES is not None:
        return _KES
    if os.path.exists(MEMORIJA_FAJL):
        try:
            d = json.load(open(MEMORIJA_FAJL, encoding="utf-8"))
            if isinstance(d, dict):
                _KES = d
                return _KES
        except Exception:
            pass
    _KES = {"reci": {}}
    return _KES

def sacuvaj_odmah():
    global _PRLJAVO
    if not _PRLJAVO or _KES is None:
        return
    try:
        reci_baza = _KES.get("reci", {})
        if len(reci_baza) > 5000:
            top = sorted(reci_baza.items(), key=lambda x: sum(x[1].values()), reverse=True)[:3500]
            _KES["reci"] = dict(top)
        json.dump(_KES, open(MEMORIJA_FAJL, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        _PRLJAVO = False
    except Exception:
        pass

atexit.register(sacuvaj_odmah)

def _tokeni(txt):
    stop = {
        "cena", "cene", "cenama", "akcija", "popust", "novi", "nova", "novo",
        "muski", "zenski", "deciji", "shoppster", "gymbeam", "tirendo",
        "srbija", "rsd", "iskoristi", "online", "najbolja", "ponuda", "kupi"
    }
    reci = re.findall(r"[a-zčćžšđ]{4,}", str(txt or "").lower())
    return [r for r in reci if r not in stop][:12]

def zapamti_siguran_pogodak(txt, soba_id):
    global _PRLJAVO
    if not soba_id or soba_id == 0:
        return
    d = _ucitaj()
    reci_baza = d.setdefault("reci", {})
    s_str = str(int(soba_id))
    for r in _tokeni(txt):
        stat = reci_baza.setdefault(r, {})
        stat[s_str] = int(stat.get(s_str, 0)) + 1
        _PRLJAVO = True

def predlozi_sobu(txt, podrazumevana):
    d = _ucitaj()
    reci_baza = d.get("reci", {})
    glasovi = {}
    for r in _tokeni(txt):
        stat = reci_baza.get(r)
        if not stat:
            continue
        ukupno = sum(stat.values())
        if ukupno < 3:
            continue
        best_s, best_cnt = max(stat.items(), key=lambda x: x[1])
        sigurnost = best_cnt / ukupno
        if sigurnost >= 0.80:
            glasovi[int(best_s)] = glasovi.get(int(best_s), 0.0) + (sigurnost * best_cnt)
    if not glasovi:
        return podrazumevana
    return max(glasovi.items(), key=lambda x: x[1])[0]
