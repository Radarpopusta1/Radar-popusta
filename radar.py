import statistics
import skeneri
import telegram_slanje
import random
import naucni_motor
import datetime
import os, signal
if hasattr(signal, "SIGALRM"):
    signal.signal(signal.SIGALRM, lambda *a: os._exit(0))
    signal.alarm(420)
import dnevni_top
import soba_klasifikator
import urllib.parse
import sys
def proveri_eponuda_cenu(naziv, nasa_cena, min_prag=2000):
    if nasa_cena < min_prag:
        return True, ""
    try:
        import urllib.request, urllib.parse, re
        reci = [w for w in re.sub(r"[^a-zA-Z0-9šđčćžŠĐČĆŽ\s-]", " ", naziv).split() if len(w) >= 2][:5]
        if len(reci) < 2:
            return True, ""
        q = urllib.parse.quote(" ".join(reci))
        _ep_u = "https:" + "//eponuda." + "com/pretraga?q=" + str(q)
        try:
            from curl_cffi import requests as _c_ep
            html = _c_ep.get(_ep_u, impersonate="chrome", timeout=6).text
        except Exception:
            req = urllib.request.Request(_ep_u, headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=4).read().decode("utf-8", errors="ignore")
        cene = []
        for m in re.findall(r"(\d{1,3}(?:\.\d{3})+)\s*(?:rsd|din)", html, re.I):
            val = float(m.replace(".", ""))
            if nasa_cena * 0.45 <= val <= nasa_cena * 2.2:
                cene.append(val)
        if cene:
            najmanja = min(cene)
            if najmanja < nasa_cena * 0.96:
                print(f"BLOKIRANO (ePonuda ima jeftinije {najmanja:.0f} vs {nasa_cena:.0f}): {naziv[:45]}", flush=True)
                return False, ""
            if nasa_cena <= najmanja:
                return True, "<b>✅ PROVERENO NAJNIŽA CENA</b>\n"
    except Exception:
        pass
    return True, ""

import dodaci
from marketi_i_apoteke import BRENDOVI as _SR_BRENDOVI, SR_HITOVI as _SR_HITOVI
import gzip, json, os, re, time, urllib.parse, urllib.request

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"
BAZA_FAJL = "prodavnice_cene.json"
MIN_POPUST = 20
DM_KATEGORIJE = ["010000", "020000", "030000", "040000", "050000"]

SV_MREZA = [
    ("Buzz", "www.buzzsneakers.rs", "/patike"),
    ("Buzz", "www.buzzsneakers.rs", "/odeca"),
    ("Sport Vision", "www.sportvision.rs", "/patike"),
    ("Sport Vision", "www.sportvision.rs", "/odeca"),
    ("Extra Sports", "www.extrasports.com", "/SRB_rs/patike"),
    ("Extra Sports", "www.extrasports.com", "/SRB_rs/odeca"),
    ("Tike", "www.tike.rs", "/patike"),
    ("Run n More", "www.runnmore.com", "/patike"),
]

PLANETA_KATEGORIJE = ["/muskarci/obuca/patike.html", "/zene/obuca/patike.html"]
DJAK_KATEGORIJE = ["/patike", "/odeca"]
NSPORT_KATEGORIJE = ["/patike", "/odeca"]
INTERSPORT_KATEGORIJE = ["/patike", "/odeca"]
BEOSPORT_KATEGORIJE = ["/muskarci/obuca/patike", "/zene/obuca/patike"]
DECATHLON_KATEGORIJE = ["/17034-muska-obuca", "/17035-zenska-obuca"]
JASMIN_KATEGORIJE = ["/parfemi.html", "/sminka.html"]
LILLY_KATEGORIJE = [
    "/parfemi-i-toaletne-vode",
    "/sminka",
    "/lepota-i-nega/nega-lica",
    "/lepota-i-nega/nega-tela",
    "/lepota-i-nega/nega-kose",
    "/domacinstvo/pranje-vesa",
    "/domacinstvo/ciscenje",
    "/decji-kutak",
]

DM_UPITI = [
    "parfem",
    "krema",
    "sampon",
    "pampers",
    "deterdzent",
    "omeksivac",
    "dezodorans",
    "gel za tusiranje",
    "pasta za zube",
]
OFFICESHOES_KATEGORIJE = ["/patike"]
SHOESTAR_KATEGORIJE = ["/patike"]
BEBE_SAJTOVI = [
    ("Dexy Co", "https://www.dexy.co.rs", "/oprema"),
    ("Dexy Co", "https://www.dexy.co.rs", "/odeca/uzrast-0-36-meseci"),
    ("Menda", "https://www.menda.rs", "/bebi-oprema"),
    ("Menda", "https://www.menda.rs", "/decija-moda/odeca-za-bebe"),
    ("Kids Land", "https://kidsland.rs", "/oprema-za-bebe.html"),
]
CENOTEKA_KATEGORIJE = [
    "/proizvodi/kafa-i-caj/kafa",
    "/proizvodi/meso-i-mesne-preradjevine/sveze-meso",
    "/proizvodi/meso-i-mesne-preradjevine/trajni-suhomesnati-proizvodi",
    "/proizvodi/mlecni-proizvodi/mleko",
    "/proizvodi/mlecni-proizvodi/sirevi",
    "/proizvodi/slatkisi-i-grickalice/cokolade",
    "/proizvodi/osnovne-namirnice/ulje",
]  
IGRACKE_SAJTOVI = [
    ("Dexy Co Igračke", "https://www.dexy.co.rs", "/igracke"),
    ("Dexy Co Igračke", "https://www.dexy.co.rs", "/lego"),
    ("Oddo Igračke", "https://oddoigracke.rs", "/igracke"),
]
def nadji_sliku(link):
    s_uni = dodaci.nadji_sliku_uni(link, skini_stranicu)
    if s_uni: return s_uni
    s_pw = dodaci.nadji_sliku_pw(link)
    if s_pw: return s_pw
    try:
        html = skini_stranicu(link)
        if not html:
            return ""
        obrasci = [
            r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
            r'"image"\s*:\s*\\[?\s*"(https?://[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"',
            r'<img[^>]+(?:data-src|src)=["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']'
        ]
        for obr in obrasci:
            for m in re.finditer(obr, html, re.I):
                slika = m.group(1).strip()
                if any(x in slika.lower() for x in ["logo", "icon", "sprite", "banner", "svg", "1x1", "pixel", "noimage", "no-image"]):
                    continue
                if slika.startswith("//"):
                    slika = "https:" + slika
                elif slika.startswith("/"):
                    delovi = urllib.parse.urlsplit(link)
                    slika = f"{delovi.scheme}://{delovi.netloc}{slika}"
                if slika.startswith("http"):
                    return slika
    except Exception:
        pass
    return ""

def _proveri_naucni_prag(soba, naslov, stara, nova):
    if not stara or stara <= nova or nova <= 0:
        return False
    pop = ((stara - nova) / stara) * 100.0
    ust = stara - nova
    if pop > 82:
        return False
    s = int(soba) if str(soba).isdigit() else 0
    if s == 2:
        return (pop >= 20 and ust >= 2000) or (pop >= 25 and ust >= 4500)
    if s in (3, 750):
        return (pop >= 20 and ust >= 800) or (pop >= 25 and ust >= 2500)
    if s == 4:
        return (pop >= 25 and ust >= 1000) or (pop >= 20 and ust >= 4000)
    if s == 5:
        return pop >= 15 or ust >= 100
    if s == 6:
        return (pop >= 20 and ust >= 2500) or (pop >= 20 and ust >= 6000)
    if s == 7:
        return (pop >= 20 and ust >= 800) or (pop >= 25 and ust >= 2500)
    if s == 9:
        return (pop >= 20 and ust >= 1200) or (pop >= 25 and ust >= 4000)
    if s == 250:
        return (pop >= 20 and ust >= 1500) or (pop >= 22 and ust >= 5000)
    if s == 271:
        return (pop >= 25 and ust >= 1200) or (pop >= 18 and ust >= 2500)
    if s == 274:
        return (pop >= 25 and ust >= 600) or (pop >= 20 and ust >= 2000)
    if s == 1188:
        return (pop >= 20 and ust >= 1500) or (pop >= 20 and ust >= 4500)
    return pop >= 20 and ust >= 1200

_PREUSMERI_6_SOBA = {750: 274, 11: 2, 10: 7, 12: 5, 1257: 8}
DNEVNI_LIMIT_SOBA = {3: 10, 2: 9, 5: 9, 4: 7, 9: 7, 6: 6}

def _proveri_istoriju_i_limit(tekst, soba_id, link):
    import os as _os, json as _js, time as _tm_r, datetime as _dt
    _fajl = "prodavnice_cene.json"
    try:
        _b = _js.load(open(_fajl, encoding="utf-8")) if _os.path.exists(_fajl) else {}
    except Exception:
        _b = {}
    _dan = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=1))).strftime("%Y-%m-%d")
    _lim_klj = f"_dnevno_soba_{_dan}"
    _lim_na_klj = f"_dnevno_neaff_{_dan}"
    _lim_mapa = _b.get(_lim_klj, {})
    _lim_na_mapa = _b.get(_lim_na_klj, {})
    _s_klj = str(soba_id or "0")
    _max_s = DNEVNI_LIMIT_SOBA.get(int(soba_id) if str(soba_id).isdigit() else 0, 3)
    _l_low = str(link or "").lower()
    _is_aff = any(a in _l_low for a in ("shoppster", "gymbeam", "autogume", "tirendo", "aviasales", "tpo.lu", "yesim", "dognet"))
    _max_neaff = _max_s if str(soba_id) in ("5", "8") else max(1, int(_max_s))
    _prekoracen = (_lim_mapa.get(_s_klj, 0) >= _max_s) or (not _is_aff and str(soba_id) not in ("5", "8") and _lim_na_mapa.get(_s_klj, 0) >= _max_neaff)
    if _prekoracen:
        try:
            _sad_r = _tm_r.time()
            _rez = [x for x in _b.get("_rezerva_ponuda_48h", []) if _sad_r - x.get("ts", 0) <= 86400]
            if link and not any(x.get("link") == link for x in _rez):
                _rez.append({"tekst": str(tekst), "soba_id": soba_id, "link": link, "ts": _sad_r, "is_aff": _is_aff})
                _b["_rezerva_ponuda_48h"] = _rez[-500:]
                _js.dump(_b, open(_fajl, "w", encoding="utf-8"), ensure_ascii=False)
        except Exception:
            pass
        return False
    return True

def _zabelezi_reviziju(bn, status, soba_id, tekst, razlog):
    try:
        danas = time.strftime("%Y-%m-%d")
        sat_m = time.strftime("%H:%M")
        cist = re.sub(r"<[^>]+>", "", str(tekst)).strip().replace("\n", " ")[:55]
        log = bn.get(f"_rev_{danas}") or []
        log.append(f"{sat_m} | S{soba_id} | {status} {razlog} ({cist})")
        bn[f"_rev_{danas}"] = log[-40:]
        bn["_rev_zadnji_krug"] = time.strftime("%Y-%m-%d %H:%M")
    except Exception:
        pass


def _naucni_skor_artikla(naziv, radnja, cena, stara, soba_id, bn):
    try:
        pop = max(0.0, (1.0 - float(cena) / float(stara)) * 100.0) if float(stara) > float(cena) > 0 else 0.0
        st = json.load(open("klikovni_stat.json", encoding="utf-8")) if os.path.exists("klikovni_stat.json") else {}
        rad_k = (st.get("radnje") or {}).get(str(radnja), 0)
        tot_k = max(1, int(st.get("ukupno", 1)))
        bayes_ctr = (rad_k + 2.0) / (tot_k + 20.0)
        ist_c = bn.get(f"_hist_{_klj_n_fn(naziv)}") or []
        z_bonus = 1.25 if (len(ist_c) >= 3 and float(cena) <= min(ist_c)) else 1.0
        return (pop * 0.7 + bayes_ctr * 100.0 * 0.3) * z_bonus
    except Exception:
        return 0.0

def _klj_n_fn(s):
    return re.sub(r"[^a-z0-9 ]", "", str(s or "").lower())[:40]

_SATNI_BROJAC_SOBA = {}
_DNEVNI_GLOBALNI_BROJAC = {"datum": "", "broj": 0}

def posalji_telegram(tekst, soba_id=None, link=None, slika=None, **kwargs):
    return telegram_slanje.posalji_telegram(tekst, soba_id=soba_id, link=link, slika=slika, nadji_sliku_fn=nadji_sliku, **kwargs)

def _stari_posalji_telegram(tekst, soba_id=None, link=None, slika=None, **kwargs):
    tekst = re.sub(r"(?:^|\s)#[A-Za-zČĆŽŠĐčćžšđ0-9_]+", "", str(tekst or "")).strip()
    tekst = re.sub(r"\n{3,}", "\n\n", tekst)
    _txt_low = tekst.lower()
    if soba_id in (None, 0, 1) and "dobrodošli u radar popusta" not in _txt_low:
        return None
    if isinstance(soba_id, int) and soba_id in _PREUSMERI_6_SOBA:
        soba_id = _PREUSMERI_6_SOBA[soba_id]
    if soba_id not in (None, 0, 1):
        _danas_g = datetime.date.today().isoformat()
        if _DNEVNI_GLOBALNI_BROJAC["datum"] != _danas_g:
            _DNEVNI_GLOBALNI_BROJAC["datum"] = _danas_g
            _DNEVNI_GLOBALNI_BROJAC["broj"] = 0
        if _DNEVNI_GLOBALNI_BROJAC["broj"] >= 48:
            return None
        # Zastita od laznih spajanja cena (maskica vs telefon = -99%, ventil vs guma = -98%)
        _m_pop = re.search(r"-(\d{2,3})\s*%", _txt_low)
        if _m_pop:
            _p_val = int(_m_pop.group(1))
            _max_doz = 83 if soba_id in (2, 3) else 76
            if _p_val > _max_doz:
                return None
    _lnk_low = str(link or "").lower()
    if any(g in _txt_low or g in _lnk_low for g in ("tirendo", "hankook", "dunlop", "bridgestone", "michelin", "continental", "pirelli", "goodyear", "zimske gume", "letnje gume")):
        soba_id = 6
        if "stara cena:" not in _txt_low and "eponud" not in _txt_low and "medijan" not in _txt_low and "ušteda:" not in _txt_low and "usteda:" not in _txt_low:
            return None
        _tk = f"gume_{int(__import__('time').time() // 3600)}"
        if _SATNI_BROJAC_SOBA.get(_tk, 0) >= 1:
            return None
        _SATNI_BROJAC_SOBA[_tk] = 1
    if soba_id:
        _sk = f"{int(soba_id)}_{int(__import__('time').time() // 3600)}"
        if _SATNI_BROJAC_SOBA.get(_sk, 0) >= 2:
            return None
        _SATNI_BROJAC_SOBA[_sk] = _SATNI_BROJAC_SOBA.get(_sk, 0) + 1
    if link and (any(x in link.lower() for x in ('mastercard.rs', 'najcesca-pitanja', 'uslovi-koriscenja', 'koliko-kosta-isporuka')) or '/#' in link):
        return None
    if tekst and soba_id:
        _txt_cist = re.sub(r"<[^>]+>", "", str(tekst))
        _m_nas = re.search(r"(?:📦|👟|💻|🏠|🚗|👗|👶|🧸|💊|✈️|🛒)\s*([^\n]+)", _txt_cist)
        _nas_t = _m_nas.group(1).strip() if _m_nas else str(tekst)[:120]
        _nova_s, _ = soba_klasifikator.koriguj_sobu("", _nas_t, int(soba_id), str(tekst)[:80])
        if isinstance(_nova_s, int) and _nova_s in _PREUSMERI_6_SOBA:
            _nova_s = _PREUSMERI_6_SOBA[_nova_s]
        if _nova_s != int(soba_id):
            soba_id = _nova_s
            _tag_map = {2: "#sport", 4: "#bebe", 5: "#hrana", 6: "#tehnika", 7: "#igracke", 8: "#putovanja", 9: "#moda", 250: "#dom", 271: "#auto", 274: "#apoteka"}
            if _nova_s in _tag_map:
                tekst = re.sub(r"#(?:sport|bebe|hrana|tehnika|igracke|putovanja|moda|dom|auto|apoteka)\b", _tag_map[_nova_s], str(tekst))
        # 7-dnevna zastita od duplih naslova (i kad radnja promeni URL)
        try:
            import json as _jn, time as _tn, os as _on
            _klj_n = re.sub(r"\W+", "", _nas_t.lower())[:55]
            if len(_klj_n) >= 8 and int(soba_id) not in (5, 8):
                _bn = _jn.load(open("prodavnice_cene.json", encoding="utf-8")) if _on.path.exists("prodavnice_cene.json") else {}
                _nd = _bn.setdefault("_naslovi_7d", {})
                _sad = int(_tn.time())
                _nd = {k: v for k, v in _nd.items() if _sad - int(v) < 7 * 86400}
                if _klj_n in _nd:
                    _zabelezi_reviziju(_bn, "⛔", soba_id, tekst, "Duplikat u 7 dana")
                    return False
                _otisak = re.sub(r"\b(40mm|42mm|44mm|45mm|46mm|bt|bluetooth|wifi|lte|black|white|silver|gray|grey|crni|beli|sivi|plavi|xl|xxl|l|m|s)\b", "", _klj_n)
                _otisak = re.sub(r"\s+", " ", _otisak).strip()[:32]
                _ot_k = f"_ot_{soba_id}_{_otisak}"
                if _otisak and (_sad - int(_bn.get(_ot_k, 0))) < 21600:
                    _zabelezi_reviziju(_bn, "⛔", soba_id, tekst, "Sličan model u 6h")
                    return False
                if _otisak:
                    _bn[_ot_k] = _sad
                _b_prva = (_klj_n.split()[0] if _klj_n.split() else "")
                _br_k = f"_br_{soba_id}_{_b_prva}_{_sad // 14400}"
                if len(_b_prva) > 2 and int(_bn.get(_br_k, 0)) >= 1:
                    _zabelezi_reviziju(_bn, "⛔", soba_id, tekst, f"Limit brenda ({_b_prva}) 1/4h")
                    return False
                if len(_b_prva) > 2:
                    _bn[_br_k] = int(_bn.get(_br_k, 0)) + 1

                _rad_m = re.search(r"🏪\s*<b>([^<]+)</b>", str(tekst))
                _rad_ime = (_rad_m.group(1).strip().lower() if _rad_m else "ostalo")
                _rs_k = f"_rs_{soba_id}_{_rad_ime}_{_sad // 14400}"
                _rd_k = f"_rd_{soba_id}_{_rad_ime}_{time.strftime('%Y-%m-%d')}"
                if "gymbeam" in _rad_ime and int(soba_id) == 9 and (int(_bn.get(_rs_k, 0)) >= 1 or int(_bn.get(_rd_k, 0)) >= 2):
                    _zabelezi_reviziju(_bn, "⛔", soba_id, tekst, "GymBeam limit (Odeća/Moda)")
                    return False
                _bn[_rs_k] = int(_bn.get(_rs_k, 0)) + 1
                _bn[_rd_k] = int(_bn.get(_rd_k, 0)) + 1
                _dan_s = f"_dan_{soba_id}_{time.strftime('%Y-%m-%d')}"
                _bn[_dan_s] = int(_bn.get(_dan_s, 0)) + 1
                _zabelezi_reviziju(_bn, "✅", soba_id, tekst, "Objavljeno")
                _sat_k = f"_sat_{soba_id}_{_sad // 3600}"
                if int(soba_id or 0) not in (8, 274):
                    _m_c = re.search(r'(?:Nova cena|Akcijska cena|Akcija|Cena)[^0-9]*([0-9][0-9.]*)', str(tekst))
                    _m_s = re.search(r'(?:Stara cena|Redovna cena|<s>)[^0-9]*([0-9][0-9.]*)', str(tekst))
                    if _m_c:
                        _ca = float(_m_c.group(1).replace('.', ''))
                        _cs = float(_m_s.group(1).replace('.', '')) if _m_s else 0.0
                        _ok_p, _raz_p = soba_klasifikator.proveri_realni_popust(_klj_n, _ca, _cs, float(locals().get("_ep_min", 0) or 0), _bn, soba_id)
                        if "NIVO 1" in _raz_p and "TOP PONUDA • ISPOD TRŽIŠNOG PROSEKA" not in tekst:
                            tekst = "🏆 TOP PONUDA • ISPOD TRŽIŠNOG PROSEKA\n" + tekst
                        if not _ok_p:
                            _zabelezi_reviziju(_bn, '⛔', soba_id, tekst, _raz_p)
                            return False
                if int(_bn.get(_sat_k, 0)) >= 2 and int(soba_id) not in (0, 5, 8):
                    _zabelezi_reviziju(_bn, "⛔", soba_id, tekst, "Satni limit sobe (3/h)")
                    return False
                _bn[_sat_k] = int(_bn.get(_sat_k, 0)) + 1
                _nd[_klj_n] = _sad
                _bn["_naslovi_7d"] = _nd
                _jn.dump(_bn, open("stanje_sistema.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        except Exception:
            pass
    _orig_u = str(link or "")
    if link and _orig_u.startswith("http") and "/api/go?" not in _orig_u:
        _m = re.search(r"https?://(?:www\\.)?([^/]+)", str(link))
        _s = (_m.group(1).split(".")[0].capitalize()) if _m else "Grupa"
        link = "https://radar-popusta." + "vercel.app/api/go?s=" + urllib.parse.quote(_s) + "&u=" + urllib.parse.quote(str(link))
    _pl=set(json.load(open("poslati_linkovi.json",encoding="utf-8"))) if os.path.exists("poslati_linkovi.json") else set()
    _cl=_orig_u.split("?")[0].rstrip("/") if link else ""
    _m_t=re.search(r"📦\s*(?:<b>)?([^<\n]{8,60})",str(tekst))
    _cn=_m_t.group(1).strip().lower()[:45] if _m_t else ""
    if (_cl and _cl in _pl) or (_cn and f"n:{_cn}" in _pl): return False
    if _cl: _pl.add(_cl)
    if _cn: _pl.add(f"n:{_cn}")
    json.dump(list(_pl)[-6000:],open("poslati_linkovi.json","w",encoding="utf-8"),ensure_ascii=False)
    try:
        _is_aff_r = any(a in (_orig_u + " " + str(tekst)).lower() for a in ("shoppster", "gymbeam", "autogume", "tirendo", "aviasales", "yesim", "dognet", "tpo.lu"))
        if not _is_aff_r and str(soba_id) not in ("0", "5", "8", "242"):
            _m_rad = re.search(r"(?:\(|\|\s*)([A-Za-zČĆŽŠĐčćžšđ0-9 ._-]{3,25})(?:\)|\n)", str(tekst).splitlines()[0])
            if _m_rad:
                _r_ime = _m_rad.group(1).strip().lower()
                import datetime as _dt_r
                _sat_klj = f"_sat_radnja_{_dt_r.datetime.now().strftime('%Y%m%d%H')}_{soba_id}_{_r_ime}"
                _bz_r = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
                if _bz_r.get(_sat_klj, 0) >= 1:
                    return False
                _bz_r[_sat_klj] = 1
                json.dump(_bz_r, open("stanje_sistema.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception:
        pass
    try:
        _sid_i = int(soba_id) if str(soba_id).isdigit() else 0
        if _sid_i not in (0, 5, 8, 271) and "Stara cena:" in str(tekst) and "Nova cena:" in str(tekst):
            _m_st2 = re.search(r"Stara cena:\s*(?:<s>)?([0-9.,]+)", str(tekst))
            _m_nv2 = re.search(r"Nova cena:\s*(?:<b>)?([0-9.,]+)", str(tekst))
            _m_nz2 = re.search(r"📦\s*([^\n]+)", str(tekst))
            if _m_st2 and _m_nv2:
                def _pn2(v):
                    v = v.strip()
                    if "," in v and "." in v: return float(v.replace(".", "").replace(",", "."))
                    if "." in v and len(v.split(".")[-1]) == 3: return float(v.replace(".", ""))
                    return float(v.replace(",", "."))
                _vst2, _vnv2 = _pn2(_m_st2.group(1)), _pn2(_m_nv2.group(1))
                _realna_st = _vst2
                if link and os.path.exists("prodavnice_cene.json"):
                    _bz2 = json.load(open("prodavnice_cene.json", encoding="utf-8"))
                    _rec2 = _bz2.get(link)
                    if isinstance(_rec2, dict):
                        _ist_c = float(_rec2.get("stara_cena") or _rec2.get("cena") or 0)
                        if _vnv2 < _ist_c < _realna_st:
                            _realna_st = _ist_c
                if _m_nz2 and ((_vst2 - _vnv2) / _vst2) >= 0.45:
                    _ok_ep2, _ep_min2 = proveri_eponuda_cenu(_m_nz2.group(1), _vnv2)
                    if not _ok_ep2:
                        return False
                    if _ep_min2 and _vnv2 < _ep_min2 < _realna_st:
                        _realna_st = float(_ep_min2)
                if _realna_st < _vst2:
                    if not _proveri_naucni_prag(_sid_i, _m_nz2.group(1) if _m_nz2 else "", _realna_st, _vnv2):
                        return False
                    _npop2 = int(round(((_realna_st - _vnv2) / _realna_st) * 100))
                    _nust2 = int(round(_realna_st - _vnv2))
                    _fmt_st2 = f"{int(round(_realna_st)):,}".replace(",", ".")
                    _fmt_ust2 = f"{_nust2:,}".replace(",", ".")
                    tekst = re.sub(r"Stara cena:\s*<s>[^<]+</s>", f"Stara cena: <s>{_fmt_st2} RSD</s>", str(tekst), count=1)
                    tekst = re.sub(r"Ušteda:\s*<b>[^<]+</b>", f"Ušteda: <b>{_fmt_ust2} RSD</b>", str(tekst), count=1)
                    tekst = re.sub(r"-\d+(?:[.,]\d+)?%", f"-{_npop2}%", str(tekst), count=1)
    except Exception:
        pass

    try:
        _m_st = re.search(r"Stara cena:\s*(?:<s>)?([0-9.,]+)", str(tekst))
        _m_nv = re.search(r"Nova cena:\s*(?:<b>)?([0-9.,]+)", str(tekst))
        if _m_st and _m_nv:
            def _p_num(v):
                v = v.strip()
                if "," in v and "." in v:
                    return float(v.replace(".", "").replace(",", "."))
                if "." in v and len(v.split(".")[-1]) == 3:
                    return float(v.replace(".", ""))
                return float(v.replace(",", "."))
            _v_st, _v_nv = _p_num(_m_st.group(1)), _p_num(_m_nv.group(1))
            if _v_st >= 10000 and _v_st > _v_nv:
                _ust_100 = f"{int(round(_v_st - _v_nv)):,}".replace(",", ".")
                tekst = re.sub(
                    r"(?:PAD CENE|AKCIJA|POPUST)\s*\(([^)]+)\)\s*(-?\d+(?:[.,]\d+)?%)",
                    rf"UŠTEDA {_ust_100} RSD (\1) \2",
                    str(tekst),
                    count=1
                )
    except Exception:
        pass
    _txt_al = (str(tekst) + " " + str(link)).lower()
    _rec_alat = (
        "bušilic", "busilic", "бушилиц", "brusilic", "брусилиц", "tester", "тестер",
        "trimer", "тример", "kosačic", "kosacic", "косачиц", "kosilic", "косилиц",
        "šrafilic", "srafilic", "шрафилиц", "odvijač", "odvijac", "одвијач",
        "kompresor", "компресор", "varenje", "варење", "zavariv", "заварив",
        "agregat", "агрегат", "pumpa za vodu", "пумпа за воду", "hidropak", "хидропак",
        "perač pod pritiskom", "perac pod pritiskom", "перач под притиском",
        "ubodna", "убодна", "cirkular", "циркулар", "glodalic", "глодалиц",
        "čekić", "cekic", "чекић", "ključev", "kljucev", "кључев", "gedor", "гедор",
        "klešt", "klest", "клешт", "merdevin", "мердевин", "baštensk", "bastensk", "баштенск",
        "prskalic", "прскалиц", "motokultivator", "мотокултиватор", "cepač", "cepac", "цепач",
        "duvač lišća", "duvac lisca", "дувач лишћа", "živa ograda", "ziva ograda", "жива ограда",
        "aku ", "аку ", "set alata", "сет алата", "kofer sa alatom", "кофер са алатом",
        "makita", "макита", "dewalt", "деволт", "milwaukee", "милвоки", "einhell", "ајнхел",
        "metabo", "метабо", "hilti", "хилти", "black+decker", "black & decker", "black&decker",
        "stanley", "стенли", "skil", "скил", "ryobi", "риоби", "worx", "parkside", "парксајд",
        "scheppach", "шепах", "fieldmann", "филдман", "iskra", "искра", "ingco", "ингко",
        "womax", "вомакс", "graphite", "yato", "dremel", "дремел", "karcher", "kärcher", "керхер",
        "lavor", "лавор", "stihl", "штил", "husqvarna", "хускварна", "villager", "вилиџер",
        "al-ko", "gardena", "гардена", "fiskars", "фискарс", "oleo-mac", "unior", "униор",
        "knipex", "книпекс", "wera", "wiha", "beta", "facom", "proxxon", "tactix", "hogert",
        "kraft&dele", "kzubr", "bavaria", "stayer", "perles", "fein", "festool", "фестул",
        "hikoki", "хикоки", "rotary", "rothenberger", "ridgid", "telwin", "hugong", "varstroj",
        "варстрој", "okov", "оков", "woby", "воби", "uradi sam", "уради сам"
    )
    _nije_bela_tehnika = not any(b in _txt_al for b in ("veš mašin", "ves masin", "frižider", "frizider", "sudomašin", "sudomasin", "usisivač", "usisivac", "mikser", "blender", "pegla", "fen za kosu"))
    if soba_id in (250, 4, 5, 3) and _nije_bela_tehnika and (any(k in _txt_al for k in _rec_alat) or ("bosch" in _txt_al and soba_id in (250, 5))):
        soba_id = 6
    import re as _re_h, json as _js_h
    _ok_il = _proveri_istoriju_i_limit(tekst, soba_id, link)
    _oz_il = _ak_il = None; _nv_il = _st_il = 0
    _b_il = _js_h.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    import datetime as _dt_h
    _lk_il = f"_dnevno_soba_{_dt_h.datetime.now(_dt_h.timezone(_dt_h.timedelta(hours=1))).strftime('%Y-%m-%d')}"
    _sk_il = str(soba_id or "0")

    if not _ok_il:
        return False
    if _oz_il and _oz_il.strip() not in str(tekst):
        tekst = _oz_il + str(tekst)
    _lim_m = _b_il.get(_lk_il, {})
    _lim_m[_sk_il] = _lim_m.get(_sk_il, 0) + 1
    _b_il[_lk_il] = _lim_m
    if _ak_il and _nv_il > 0:
        _ist_m = _b_il.get("_istorija_objava", {})
        _ist_m[_ak_il] = {"cena": _nv_il, "stara": _st_il, "redovna": False}
        if len(_ist_m) > 5000:
            for _k_del in list(_ist_m.keys())[:-5000]:
                del _ist_m[_k_del]
        _b_il["_istorija_objava"] = _ist_m
    try:
        _js_h.dump(_b_il, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass
    _m_h = _re_h.search(r"(-?\d{2})%", str(tekst))
    if _m_h:
        _p_h = abs(int(_m_h.group(1)))
        _ht = "#popust50" if _p_h >= 50 else ("#popust40" if _p_h >= 40 else ("#popust30" if _p_h >= 30 else ("#popust20" if _p_h >= 20 else "")))
        pass
    if "Ušteda:" not in str(tekst) and "Nova cena:" in str(tekst):
        _ms = _re_h.search(r"Stara cena:[^0-9]*([0-9.,]+)", str(tekst))
        _mn = _re_h.search(r"Nova cena:[^0-9]*([0-9.,]+)", str(tekst))
        if _ms and _mn:
            _s1, _n1 = _ms.group(1), _mn.group(1)
            _vs = float(_s1.replace(",", "")) if ("." in _s1 and "," in _s1) else float(_s1.replace(".", "").replace(",", "."))
            _vn = float(_n1.replace(",", "")) if ("." in _n1 and "," in _n1) else float(_n1.replace(".", "").replace(",", "."))
            if _vs > _vn:
                _u_str = f"{(_vs - _vn):,.0f}".replace(",", ".")
                tekst = chr(10).join((ln + chr(10) + f"💰 Ušteda: <b>{_u_str} RSD</b>") if "Nova cena:" in ln else ln for ln in str(tekst).split(chr(10)))
    _sat_sr = (datetime.datetime.utcnow().hour + 1) % 24
    if _sat_sr >= 23 or _sat_sr < 7:
        print("TIHI NOCNI REZIM (23:00-07:00h): preskacem slanje u Telegram da ne budim korisnike.", flush=True)
        return
    import time; time.sleep(3.5)
    domen = "api.telegram.org"
    slika = slika or (nadji_sliku(link) if link else "")
    if slika:
        try:
            req_img = urllib.request.Request(slika, headers={"User-Agent": "Mozilla/5.0", "Referer": link or slika})
            img_bytes = urllib.request.urlopen(req_img, timeout=12).read()
            if len(img_bytes) > 1500:
                bnd = "----RadarBoundary7MA4YWxkTrZu0gW"
                crlf = bytes([13, 10])
                delovi = []
                polja = {"chat_id": str(CHAT_ID), "caption": tekst, "parse_mode": "HTML", "disable_web_page_preview": ("t.me/radarpopusta" in tekst), "link_preview_options": json.dumps({"url": "https://yesim.app", "prefer_large_media": True} if soba_id == 8 else ({"url": re.match(r"https?://[^/]+", link).group(0), "prefer_large_media": True} if (link and "jasmin.rs" in link.lower()) else {"prefer_large_media": True}))}
                if soba_id:
                    polja["message_thread_id"] = str(soba_id)
                for k, v in polja.items():
                    delovi.append(("--" + bnd).encode("utf-8") + crlf + ("Content-Disposition: form-data; name=' + k + '").encode("utf-8") + crlf + crlf + v.encode("utf-8") + crlf)
                delovi.append((b"--" + bnd.encode() + crlf + b"Content-Disposition: form-data; name=photo; filename=slika.jpg" + crlf + b"Content-Type: image/jpeg" + crlf + crlf + img_bytes + crlf + b"--" + bnd.encode() + b"--" + crlf))
                body = b"".join(delovi)
                url = "https://" + domen + "/bot" + TOKEN + "/sendPhoto"
                zahtev = urllib.request.Request(url, data=body, headers={"Content-Type": "multipart/form-data; boundary=" + bnd})
                with urllib.request.urlopen(zahtev, timeout=8) as odgovor:
                    _res_tg = json.loads(odgovor.read().decode("utf-8"))
                    try:
                        import cistac_7dana as _c7
                        _c7.zabelezi_poruku(_res_tg, soba_id)
                    except Exception:
                        pass
                    return _res_tg
        except Exception:
            pass
    url = "https://" + domen + "/bot" + TOKEN + "/sendMessage"
    parametri = {"chat_id": CHAT_ID, "text": tekst, "parse_mode": "HTML", "disable_web_page_preview": ("t.me/radarpopusta" in tekst)}
    if soba_id:
        parametri["message_thread_id"] = soba_id
    podaci = urllib.parse.urlencode(parametri).encode("utf-8")
    zahtev = urllib.request.Request(url, data=podaci)
    try:
        with urllib.request.urlopen(zahtev, timeout=8) as odgovor:
            _res_tg = json.loads(odgovor.read().decode("utf-8"))
            try:
                import cistac_7dana as _c7
                _c7.zabelezi_poruku(_res_tg, soba_id)
            except Exception:
                pass
            return _res_tg
    except Exception as e:
        print("Greska pri slanju na Telegram:", e)
        if slika: return posalji_telegram(tekst, soba_id=soba_id, link=link, slika=None)

def skini_stranicu(url):
    zaglavlje = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "sr-RS,sr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip",
        "Referer": "https://google.rs",
    }
    kandidati = [url]
    if "://" in url and "://www." not in url:
        kandidati.append(url.replace("://", "://www.", 1))

    for meta_url in kandidati:
        try:
            zahtev = urllib.request.Request(meta_url, headers=zaglavlje)
            with urllib.request.urlopen(zahtev, timeout=8) as odgovor:
                podaci = odgovor.read()
                if odgovor.info().get("Content-Encoding") == "gzip":
                    podaci = gzip.decompress(podaci)
                html = podaci.decode("utf-8", errors="ignore")
                if len(html) > 2500 and ("RSD" in html or "din" in html or "€" in html or "price" in html):
                    return html
        except Exception:
            pass

    # Rezervni citac za sajtove koji traze JavaScript (ePonuda, Cenoteka, IKEA, JYSK...)
    try:
        jina_url = f"https://jina.ai{url}"
        zahtev_jina = urllib.request.Request(jina_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(zahtev_jina, timeout=8) as odgovor:
            return odgovor.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

def ocisti_cenu(tekst):
  cisto = re.sub(r"[^\d,\.]", "", tekst)
  if "," in cisto and "." in cisto:
    cisto = cisto.replace(".", "").replace(",", ".")
  elif "." in cisto and len(cisto.split(".")[-1]) == 3:
    cisto = cisto.replace(".", "")
  elif "," in cisto:
    cisto = cisto.replace(",", ".")
  return float(cisto)


def skeniraj_sv_mrezu(baza):
  for ime_radnje, domen, kategorija in SV_MREZA:
    print(f"Skeniram {ime_radnje} ({kategorija})...")
    for strana in range(1, 4):
      url = "https://" + domen + kategorija + (
          "" if strana == 1 else "/page-" + str(strana - 1)
      )
      try:
        html = skini_stranicu(url)
      except Exception:
        break
      kartice = html.split('class="item-data')
      novih = 0
      for kartica in kartice[1:]:
        link_m = re.search(r'<a[^>]+href="([^"]+)"[^>]+title="([^"]+)"', kartica)
        cena_m = re.search(
            r'class="current-price[^"]*".*?<span class="value">([\d\.,]+)</span>',
            kartica,
            re.S,
        )
        if link_m and cena_m:
          link = link_m.group(1).strip()
          if not link.startswith("http"):
            link = "https://" + domen + link
          try:
            cena = ocisti_cenu(cena_m.group(1))
            if link not in baza:
              baza[link] = {
                  "radnja": ime_radnje,
                  "naziv": link_m.group(2).strip(),
                  "cena": cena,
                  "tag": "#sport",
              }
              novih += 1
          except Exception:
            pass
      if novih == 0:
        break
      time.sleep(0.6)


def skeniraj_magento(ime_radnje, domen, kategorije, baza):
  for kat in kategorije:
    print(f"Skeniram {ime_radnje} ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception:
        break
      stavke = re.findall(
          r'class="product-item-link"[^>]+href="([^"]+)"[^>]*>([^<]+)</a>.*?data-price-amount="([\d\.]+)"',
          html,
          re.S,
      )
      novih = 0
      for link, naziv, cena_str in stavke:
        link = link.strip()
        if link not in baza:
          baza[link] = {
              "radnja": ime_radnje,
              "naziv": naziv.strip(),
              "cena": float(cena_str),
              "tag": "#sport",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.6)
              
      time.sleep(0.6)
def skeniraj_djak_nsport(baza):
  radnje = [
      ("Đak Sport", "://djaksport.com", DJAK_KATEGORIJE, r"([\d\.]+,\d{2})\s*RSD"),
      ("N Sport", "www.n-sport.net", NSPORT_KATEGORIJE, r"([\d\.]+)\s*RSD"),
  ]
  for ime_radnje, domen, kategorije, cena_regex in radnje:
    for kat in kategorije:
      print(f"Skeniram {ime_radnje} ({kat})...")
      for strana in range(1, 4):
        url = "https://" + domen + kat + "?page=" + str(strana)
        try:
          html = skini_stranicu(url)
        except Exception:
          break
        obrazac = (
            r'<a[^>]+href="(https://'
            + re.escape(domen)
            + r'/[^"]+)"[^>]*title="([^"]+)"[^>]*>.*?'
            + cena_regex
        )
        stavke = re.findall(obrazac, html, re.S)
        novih = 0
        for link, naziv, cena_str in stavke:
          try:
            cena = ocisti_cenu(cena_str)
            if link not in baza:
              baza[link] = {
                  "radnja": ime_radnje,
                  "naziv": naziv.strip(),
                  "cena": cena,
                  "tag": "#sport",
              }
              novih += 1
          except Exception:
            pass
        if novih == 0:
          break
        time.sleep(0.6)


def skeniraj_decathlon(baza):
  domen = "www.decathlon.rs"
  for kat in DECATHLON_KATEGORIJE:
    print(f"Skeniram Decathlon ({kat})...")
    try:
      html = skini_stranicu("https://" + domen + kat)
    except Exception:
      break
    stavke = re.findall(
        r'"name":"([^"]+)","offers":\{"@type":"Offer","price":"([\d\.]+)"[^}]*"url":"(https://www\.decathlon\.rs/[^"]+)"',
        html,
    )
    for naziv, cena_str, link in stavke:
      if link not in baza:
        baza[link] = {
            "radnja": "Decathlon",
            "naziv": naziv.strip(),
            "cena": float(cena_str),
            "tag": "#sport",
        }
    time.sleep(0.6)


def skeniraj_jasmin(baza):
  domen = "www.jasmin.rs"
  for kat in JASMIN_KATEGORIJE:
    print(f"Skeniram Jasmin ({kat})...")
    for strana in range(1, 4):
      url = "https://" + domen + kat + "?p=" + str(strana)
      try:
        html = skini_stranicu(url)
      except Exception:
        break
      stavke = re.findall(
          r'\{"item_name":"([^"]+)","item_id":"([^"]+)","currency":"RSD","item_category":"[^"]*","price":([\d\.]+)',
          html,
      )
      novih = 0
      for naziv, item_id, cena_str in stavke:
        cist_naziv = naziv.encode("utf-8").decode(
            "unicode_escape", errors="ignore"
        )
        kljuc = "https://" + domen + "/catalogsearch/result/?q=" + item_id
        if kljuc not in baza:
          baza[kljuc] = {
              "radnja": "Jasmin",
              "naziv": cist_naziv,
              "cena": float(cena_str),
              "tag": "#parfemi",
          }
          novih += 1
      if novih == 0:
        break
      time.sleep(0.6)
def izvuci_artikle_univerzalno(html, domen, radnja, tag, baza, je_putovanje=False):
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            pod = json.loads(m.group(1).strip())
            stavke = pod if isinstance(pod, list) else [pod]
            for st in stavke:
                if isinstance(st, dict) and st.get("@type") == "Product":
                    naziv = str(st.get("name", "")).strip()
                    ponuda = st.get("offers", {})
                    if isinstance(ponuda, list) and ponuda:
                        ponuda = ponuda[0]
                    cena_raw = ponuda.get("price") if isinstance(ponuda, dict) else None
                    link_raw = ponuda.get("url") if isinstance(ponuda, dict) else st.get("url", "")
                    if naziv and cena_raw and link_raw:
                        cena = float(str(cena_raw).replace(",", "."))
                        if cena > 100:
                            baza[str(link_raw)] = {"radnja": radnja, "naziv": naziv[:120], "cena": cena, "tag": tag}
        except Exception:
            pass

    if not html:
        return

    # 1. Cita JSON-LD i meta/data-price atribute (IKEA, Gigatron, BC Group, CT Shop, ePonuda)
    json_stavke = re.findall(
        r'"name"\s*:\s*"([^"]{5,120})".{0,500}?"price"\s*:\s*"?(\d+(?:\.\d+)?)"?',
        html,
        re.S,
    )
    for naziv_raw, cena_str in json_stavke:
        try:
            naziv = naziv_raw.encode("utf-8").decode("unicode_escape", errors="ignore").strip()
            cena = float(cena_str)
            if cena < 50 or len(naziv) < 5:
                continue
            kljuc = f"{domen}/#{radnja}-{naziv[:40]}"
            if kljuc not in baza:
                baza[kljuc] = {
                    "radnja": radnja,
                    "naziv": naziv,
                    "cena": cena,
                    "valuta": "EUR" if je_putovanje and cena < 2000 else "RSD",
                    "tag": tag,
                }
        except Exception:
            pass

    # 2. Cita kartice proizvoda (i HTML <a> i Markdown [Naziv](link) iz r.jina.ai)
    blokovi = re.findall(
        r'<a[^>]+href=[\'"]([^\'"]+)[\'"][^>]*>(.*?)</a>(.*?)(?=<a[^>]+href|$)',
        html,
        re.S,
    )
    for href, unutra_html, posle_html in blokovi:
        if any(x in href.lower() for x in ["javascript:", "mailto:", "tel:", "#", "facebook", "instagram", "youtube", "login", "korpa", "cart"]):
            continue
        naziv = re.sub(r"<[^>]+>", " ", unutra_html).strip()
        naziv = re.sub(r"\s+", " ", naziv)
        naziv_cist = re.sub(r"\d[\d\s.,]{1,12}\s*(?:RSD|din\.?|€|EUR).*", "", naziv, flags=re.I).strip()
        if len(naziv_cist) < 5 or len(naziv_cist) > 130:
            continue

        tekst_za_cenu = unutra_html + " " + posle_html[:600]
        if je_putovanje:
            cene_eur = re.findall(r"(\d{2,4}(?:[.,]\d{1,2})?)\s*(?:€|EUR|evra)", tekst_za_cenu, re.I)
            cene_rsd = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", tekst_za_cenu, re.I)
            if cene_eur:
                cena_val = float(cene_eur[-1].replace(",", "."))
                valuta = "EUR"
            elif cene_rsd:
                cena_val = ocisti_cenu(cene_rsd[-1].replace(" ", ""))
                valuta = "RSD"
            else:
                continue
            if cena_val <= 15:
                continue
        else:
            cene = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", tekst_za_cenu, re.I)
            if not cene:
                continue
            cena_val = ocisti_cenu(cene[-1].replace(" ", ""))
            valuta = "RSD"
            if cena_val < 50:
                continue

        link = href if href.startswith("http") else domen.rstrip("/") + "/" + href.lstrip("/")
        if link not in baza:
            baza[link] = {
                "radnja": radnja,
                "naziv": naziv_cist,
                "cena": cena_val,
                "valuta": valuta,
                "tag": tag,
            }

    # 3. Cita Markdown [Naziv](link) koji vraca r.jina.ai
    md_stavke = re.findall(r"\[([^\]]{5,120})\]\((https?://[^\s\)]+)\)(.{0,350})", html, re.S)
    for naziv_raw, link, posle_md in md_stavke:
        if any(x in link.lower() for x in ["facebook", "instagram", "youtube", "login", "korpa", "cart", "mailto:", "tel:"]):
            continue
        naziv_cist = re.sub(r"\s+", " ", naziv_raw).strip()
        cene = re.findall(r"(\d[\d\s.]{2,10}(?:,\d{2})?)\s*(?:RSD|din\.?)", posle_md, re.I)
        if not cene or link in baza:
            continue
        cena_val = ocisti_cenu(cene[-1].replace(" ", ""))
        if cena_val >= 50:
            baza[link] = {
                "radnja": radnja,
                "naziv": naziv_cist,
                "cena": cena_val,
                "valuta": "RSD",
                "tag": tag,
            }

    # 4. UNIVERZALNI_ITEMPROP_PRICE (Gigatron i sve schema.org radnje)
    try:
        for _m_ip in re.finditer(r'''itemprop=['"]price['"][^>]*>\s*([\d\.\s]+(?:,\d{1,2})?)''', html, re.I):
            _raw_p = (_m_ip.group(1) or "").strip()
            _c_clean = re.sub(r'[^\d,]', '', _raw_p).split(',')[0]
            if not _c_clean.isdigit():
                continue
            _nova_c = float(_c_clean)
            if not (300 <= _nova_c <= 900000):
                continue
            _win = html[max(0, _m_ip.start() - 5000):_m_ip.start()]
            _links = re.findall(r'''href=['"](/[^'"#]+|https?://[^'"#]+)['"]''', _win, re.I)
            _valid = [h for h in _links if len(h) > 8 and not any(x in h.lower() for x in ('/akcije', '/kategorija', '.css', '.js', '.png', '.jpg', '.svg'))]
            if not _valid:
                continue
            _href_ip = _valid[-1]
            _full_ip = _href_ip if _href_ip.startswith("http") else domen.rstrip("/") + "/" + _href_ip.lstrip("/")
            if _full_ip in baza:
                continue
            _slug = _full_ip.rstrip('/').split('/')[-1]
            _naz_ip = re.sub(r'-\d{6,}$', '', _slug).replace('-', ' ').strip().title()
            if len(_naz_ip) < 6:
                continue
            baza[_full_ip] = {
                "radnja": radnja,
                "naziv": _naz_ip[:140],
                "cena": _nova_c,
                "valuta": "RSD",
                "tag": tag,
            }
    except Exception:
        pass

    for _k_cl in list(baza.keys()):
        _v_cl = baza.get(_k_cl)
        if isinstance(_v_cl, dict):
            _n_cl = str(_v_cl.get("naziv", "")).strip()
            _nl_cl = _n_cl.lower()
            if (len(_n_cl) < 10 or len(_n_cl.split()) < 2
                or any(bad_n in _nl_cl for bad_n in ("besplatna isporuka", "opsirnije", "opširnije", "proizvodi do"))
                or any(b_seg in _k_cl.lower() for b_seg in ("/brend/", "/brand/", "/kategorija/", "/lista/", "/najcesca-pitanja", "/search/"))):
                del baza[_k_cl]

    # 5. UNIVERZALNI_KARTICA_CENA (Office Shoes, Gama Alati, Remiks i sl.)
    try:
        from bs4 import BeautifulSoup as _BS_k
        _soup_k = _BS_k(html, "html.parser")
        for _card in _soup_k.select("[class*='product-item'], [class*='product-card'], [class*='product_item'], li.product, .product-box, .item-box, article"):
            _a = _card.select_one("a[href]")
            if not _a:
                continue
            _href_k = (_a.get("href") or "").strip()
            if len(_href_k) < 8 or _href_k.startswith("#") or any(x in _href_k.lower() for x in ("javascript:", "/akcij", "/kategorij", "/brend", "/brand/", "/lista/", "/najcesca-pitanja", "/search/", "/sale", "wishlist")):
                continue
            _full_k = _href_k if _href_k.startswith("http") else domen.rstrip("/") + "/" + _href_k.lstrip("/")
            if _full_k in baza:
                continue
            _cene_k = re.findall(r'(\d{1,3}(?:\.\d{3})+)(?:,\d{2})?\s*(?:RSD|din)', _card.get_text(" ", strip=True), re.I)
            _vals_k = [float(x.replace(".", "")) for x in _cene_k if 250 <= float(x.replace(".", "")) <= 900000]
            if not _vals_k:
                continue
            _naz_k = (_a.get("title") or _a.get_text(" ", strip=True) or "").strip()
            if len(_naz_k) < 6 or "besplatna dostava" in _naz_k.lower():
                _naz_k = re.sub(r'-\d{5,}$', '', _full_k.rstrip("/").split("/")[-1]).replace("-", " ").strip().title()
            if len(_naz_k) >= 10 and len(_naz_k.split()) >= 2 and not any(bad_n in _naz_k.lower() for bad_n in ("besplatna isporuka", "opsirnije", "opširnije", "proizvodi do")):
                baza[_full_k] = {
                    "radnja": radnja,
                    "naziv": _naz_k[:140],
                    "cena": min(_vals_k),
                    "valuta": "RSD",
                    "tag": tag,
                }
    except Exception:
        pass
DM_KATEGORIJE = ["010000", "020000", "030000", "040000", "050000"]

def skeniraj_dm(baza):
    for kat in DM_KATEGORIJE:
        print(f"Skeniram dm ({kat})...")
        try:
            url = f"https://dm.rs{kat}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as r:
                podaci = json.loads(r.read().decode("utf-8"))
            for p in podaci.get("products", []):
                naziv = f"{p.get('brandName', '')} {p.get('title', '')}".strip()
                cena_obj = p.get("price", {})
                cena = float(cena_obj.get("price", {}).get("value", 0))
                rel_url = p.get("relativeUrl", "")
                if naziv and cena > 50 and rel_url:
                    link = f"https://dm.rs{rel_url}"
                    baza[link] = {
                        "radnja": "dm drogerie",
                        "naziv": naziv,
                        "cena": cena,
                        "valuta": "RSD",
                        "tag": "#parfemi",
                    }
        except Exception:
            pass
        time.sleep(0.4)
            

PLAYWRIGHT_SAJTOVI = [
    ("Gigatron", "https://gigatron.rs", "/akcije", "#tehnika"),
    ("Tehnomanija", "https://www.tehnomanija.rs", "/akcije", "#tehnika"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/zene", "#moda"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/muskarci", "#moda"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/deca", "#bebe"),
    ("Sinsay", "https://sinsay.com", "/rs/sr/kuca", "#kuca"),
    ("Pepco", "https://pepco.rs", "/proizvodi/zene/", "#moda"),
    ("Pepco", "https://pepco.rs", "/proizvodi/deca/", "#bebe"),
    ("Pepco", "https://pepco.rs", "/proizvodi/kuca/", "#kuca"),
    ("Tom Tailor", "https://tom-tailor.rs", "/zene", "#moda"),
    ("Jysk", "https://jysk.rs", "/akcija", "#kuca"),
    ("Djaksport", "https://djaksport.com", "/praznicni-popusti?erp_gender=ds_muskarci", "#patike #sport"),
    ("Alexandar Cosmetics", "https://alexandar-cosmetics.com", "/index.php/akcija", "#kozmetika"),
    ("Sportvision", "https://www.sportvision.rs", "/proizvodi/outlet-ponuda", "#patike #sport"),
    ("Petspot", "https://petspot.rs", "/proizvodi_na_akciji", "#akcija"),
    ("Matis", "https://matis.rs", "/outlet/", "#kuca"),
    ("Stefantekstil", "https://www.stefantekstil.rs", "/kategorija/akcija", "#akcija"),
    ("Ikea", "https://www.ikea.com", "/rs/sr/offers/", "#kuca #namestaj"),
    ("Knjizare Vulkan", "https://www.knjizare-vulkan.rs", "/akcije", "#akcija"),
    ("Atom", "https://www.atom.rs", "/akcije", "#tehnika"),
    ("Apotekasrbotrade", "https://www.apotekasrbotrade.rs", "/promocija", "#apoteke #suplementi"),
    ("Fabuspot", "https://fabuspot.rs", "/fabuspot/fabu-box/winter-2026-proizvod-2695/?promotion=wczge44dd3d3", "#kozmetika"),
    ("Buzzsneakers", "https://www.buzzsneakers.rs", "/proizvodi/buzz-running-offer-men/", "#patike #sport"),
    ("Benu", "https://www.benu.rs", "/benu-plus-akcije", "#apoteke #suplementi"),
    ("Ekupi", "https://www.ekupi.rs", "/rs/Philips-akcija", "#tehnika"),
    ("Ogistra Nutrition Shop", "https://www.ogistra-nutrition-shop.com", "/108-super-akcije", "#apoteke #suplementi"),
]


def skeniraj_sa_chromeom(baza):
    _preostali_pw = []
    try:
        from curl_cffi import requests as _c_chr
        _svi_pw_i_json = list(PLAYWRIGHT_SAJTOVI)
        try:
            import json as _jp_rot
            if os.path.exists("proverene_prodavnice.json"):
                _pp_list = _jp_rot.load(open("proverene_prodavnice.json", encoding="utf-8"))
                _smena = (datetime.datetime.now().hour // 8) % 3
                _deo = [x for idx_p, x in enumerate(_pp_list) if idx_p % 3 == _smena]
                _vec_k = {(x[1].replace("www.", ""), x[2].rstrip("/")) for x in _svi_pw_i_json}
                for _p_it in _deo:
                    _k_it = (_p_it["domen"].replace("www.", ""), _p_it["putanja"].rstrip("/"))
                    if _k_it not in _vec_k:
                        _vec_k.add(_k_it)
                        _svi_pw_i_json.append((_p_it["radnja"], _p_it["domen"], _p_it["putanja"], _p_it.get("tag", "#akcija")))
        except Exception:
            pass
        import threading
        from concurrent.futures import ThreadPoolExecutor
        _baza_lock = threading.Lock()
        def _skeniraj_jednu_prodavnicu(_item):
            radnja, domen, kat, tag = (_item[0], _item[1], _item[2], _item[3] if len(_item) > 3 else "#akcija")
            try:
                _ses = _c_chr.Session()
                for _pg in range(1, 5):
                    _sep_q = "&" if "?" in kat else "?"
                    _url_pg = f"{domen}{kat}" if _pg == 1 else f"{domen}{kat}{_sep_q}page={_pg}"
                    _res_c = _ses.get(_url_pg, impersonate="chrome", timeout=10)
                    if _res_c.status_code == 200 and len(_res_c.text) > 15000 and ("RSD" in _res_c.text or "din" in _res_c.text.lower() or "price" in _res_c.text.lower()):
                        with _baza_lock:
                            _pre_str = len(baza)
                            izvuci_artikle_univerzalno(_res_c.text, domen, radnja, tag, baza)
                            _novih_na_str = len(baza) - _pre_str
                        if _pg == 1:
                            print(f"curl_cffi [8x] {radnja} ({kat}) -> str.1: +{_novih_na_str} art.", flush=True)
                        elif _novih_na_str == 0:
                            break
                        else:
                            print(f" + {radnja} str.{_pg}: +{_novih_na_str} art.", flush=True)
                    else:
                        if _pg == 1:
                            with _baza_lock:
                                _preostali_pw.append(_item)
                        break
            except Exception:
                with _baza_lock:
                    _preostali_pw.append(_item)
        with ThreadPoolExecutor(max_workers=8) as _pool_cffi:
            list(_pool_cffi.map(_skeniraj_jednu_prodavnicu, _svi_pw_i_json))
    except Exception:
        _preostali_pw = list(PLAYWRIGHT_SAJTOVI)
    if not _preostali_pw:
        return
    try:
        if sys.platform == 'android': raise RuntimeError('Android preskace Chrome')
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            _ua_pw = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            _stavke_pw = [(_x[0], _x[1], _x[2], _x[3] if len(_x) > 3 else "#akcija") for _x in _preostali_pw]
            _tabovi = [browser.new_page(user_agent=_ua_pw), browser.new_page(user_agent=_ua_pw)]
            for _idx_pw in range(0, len(_stavke_pw), 2):
                _par = _stavke_pw[_idx_pw:_idx_pw + 2]
                for _ti, (radnja, domen, kat, tag) in enumerate(_par):
                    print(f"Chrome [2-tab] skenira {radnja} ({kat})...", flush=True)
                    try:
                        _tabovi[_ti].goto(f"{domen}{kat}", timeout=8000, wait_until="domcontentloaded")
                    except Exception:
                        pass
                _tabovi[0].wait_for_timeout(1600)
                for _ti, (radnja, domen, kat, tag) in enumerate(_par):
                    try:
                        _tabovi[_ti].evaluate("window.scrollTo(0, document.body.scrollHeight/2);")
                    except Exception:
                        pass
                _tabovi[0].wait_for_timeout(1100)
                for _ti, (radnja, domen, kat, tag) in enumerate(_par):
                    try:
                        izvuci_artikle_univerzalno(_tabovi[_ti].content(), domen, radnja, tag, baza)
                    except Exception:
                        pass
            browser.close()
    except Exception as e:
        print(f"Chrome greska: {e}")

def skeniraj_bebe(baza):
    skeniraj_sa_chromeom(baza)

def skeniraj_cenoteku(baza):
    try:
        from curl_cffi import requests as c_req
        from bs4 import BeautifulSoup
        from radar_baza import init_db, norm_tekst
    except Exception:
        return

    kategorije = [
        "/kafa/", "/praskasti-deterdzenti-za-ves/", "/tecni-deterdzenti-za-ves/",
        "/omeksivac-za-ves/", "/deterdzent-za-posude/", "/pelene/",
        "/mleko/", "/ulje/", "/pivo/", "/vino/",
        "/pecenica-prsuta-slanina/", "/sveze-meso/", "/salama/",
        "/cokolade/", "/keks-vafl-biskvit/", "/cokoladice-i-stanglice/",
        "/brasno/", "/secer/", "/sirce/",
        "/jaja/", "/jogurt/", "/sirevi/", "/sirni-namazi/", "/kiselo-mleko/",
        "/voce/", "/povrce/", "/smrznuto-povrce/", "/smrznuto-voce/", "/smrznuta-riba-i-meso/",
        "/sokovi/", "/gazirani-sokovi/", "/voda/",
        "/papirna-konfekcija/", "/gelovi-za-tusiranje/",
        "/decija-hrana/", "/mleko-za-bebe/",
        "/suva-hrana-za-pse/", "/suva-hrana-za-macke/",
        "/viski/", "/rakija/", "/votka/", "/dzin/", "/brendi-i-konjak/", "/likeri/", "/sajder/"
    ]
    spisak_reci = (
        "kafa","grand","doncafe","jacobs","nescafe","ulje","dijamant","iskon","vital","secer","brasno",
        "mleko","jogurt","sir","maslac","jaja","meso","piletina","cokolada","milka","plazma","med",
        "sok","voda","pivo","zajecarsko","jelen","lav","niksicko","apatinsko","valjevsko","jagodinsko",
        "merak","lowenbrau","heineken","carlsberg","tuborg","staropramen","bavaria","nektar","budweiser",
        "corona","stella artois","amstel","becks","beck's","pilsner","kozel","hoegaarden","leffe",
        "erdinger","paulaner","moretti","kronenbourg","blanc","somersby","dogma","kabinet","salto",
        "prsuta","kulen","cajna","pecenica","vrat","slanina","panceta","sunka","stisnjena","mortadela",
        "parizer","salama","kobasica","virsle","pasteta","zlatiborac","carnex","yuhor","neoplanta",
        "matijevic","topola","pik","gavrilovic","podravka","poli","perutnina","cekin","wudy","aia",
        "agrimes","kotlenik","kosmajska","sremac","ariel","persil","merix","lenor","prasak","kapsule",
        "omeksivac","deterdzent","finish","fairy","toalet papir","pelene","pampers","violeta","sampon","pasta za zube"
    )
    danas = datetime.date.today().isoformat()
    ist = baza.setdefault("_istorija_objava", {})
    limit_dnevno = 12 if datetime.datetime.now().weekday() in (4, 5) else 6
    objavljeno_danas = sum(1 for k, v in ist.items() if "cenoteka.rs" in str(k) and str(v) == danas)

    _smena_c = (datetime.datetime.now().hour // 8) % 3
    izabrane = kategorije[_smena_c::3] + kategorije[:6]
    prikupljeno = []

    for kat in izabrane:
        try:
            url_kat = "https://cenoteka.rs" + kat
            resp = c_req.get(url_kat, impersonate="chrome", timeout=12)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            vidjeni_kat = set()
            for el in soup.select("a[href*='/p/']"):
                blk = el.find_parent("article")
                if not blk:
                    continue
                hr = el.get("href", "")
                if hr and not hr.startswith("http"):
                    hr = "https://cenoteka.rs" + hr
                if not hr or hr in vidjeni_kat:
                    continue
                vidjeni_kat.add(hr)

                txt = re.sub(r"\s+", " ", blk.get_text(" ", strip=True))
                lista_cena = []
                for sirovo in re.findall(r"\b\d{1,3}(?:\.\d{3})*,\d{2}\b", txt):
                    try:
                        val = float(sirovo.replace(".", "").replace(",", "."))
                        if 35 <= val <= 25000:
                            lista_cena.append(val)
                    except Exception:
                        pass
                lista_cena.sort()

                naziv_art = (el.get("title") or "").strip()
                if len(naziv_art) < 5:
                    _img_el = blk.find("img", alt=True)
                    naziv_art = (_img_el["alt"] if _img_el else "").strip()
                if len(naziv_art) < 5:
                    naziv_art = re.sub(r"\b\d{1,3}(?:\.\d{3})*,\d{2}\b.*", "", txt).strip(" -|•")
                naziv_art = re.sub(r"^(?:A-Ž\s*)?(?:-?\s*\d+\s*%\s*)?(?:Uporedi cene\s*)?", "", naziv_art, flags=re.I).strip()

                if not lista_cena or len(naziv_art) < 5:
                    continue

                c_min = int(round(lista_cena[0]))
                c_max = int(round(lista_cena[-1])) if lista_cena[-1] > lista_cena[0] else c_min
                prikupljeno.append((hr, naziv_art[:120], c_min, c_max, kat))

                if hr in ist or objavljeno_danas >= limit_dnevno:
                    continue

                rec_30 = baza.get(hr) if isinstance(baza.get(hr), dict) else {}
                ist_30 = [float(x) for x in (rec_30.get("cene") or rec_30.get("istorija") or []) if x]
                med_30 = sorted(ist_30)[len(ist_30)//2] if ist_30 else 0
                ref_max = max(lista_cena[-1], med_30)

                if (lista_cena[0] >= 150 and any(w in naziv_art.lower() for w in spisak_reci)
                    and not any(x in kat for x in ("brasno", "secer", "sirce", "jaja", "voda", "voce", "povrce"))
                    and ref_max >= lista_cena[0] * 1.15 and (ref_max - lista_cena[0]) >= 150):
                    mn, mx = lista_cena[0], ref_max
                    naslov_b = f"🛒 <b>NAJNIŽE U MARKETIMA (Cenoteka)</b>\n📉 <b>-{round(((mx-mn)/mx)*100)}% u odnosu na druge lance</b>"
                    msg = f"{naslov_b}\n\n📦 <b>{naziv_art[:90]}</b>\n✅ Najniža cena u lancima: <b>{int(mn):,} RSD</b>\n👉 <a href=\"{hr}\">Uporedi sve markete (Maxi, Idea, Roda, Lidl, DIS)</a>\n#hrana #marketi".replace(",", ".")
                    if posalji_telegram(msg, soba_id=5, link=hr):
                        ist[hr] = danas
                        objavljeno_danas += 1
        except Exception as ec:
            print(f"Cenoteka greska ({kat}): {ec}", flush=True)

    try:
        import time as _t_cen
        conn_c = init_db()
        cur_c = conn_c.cursor()
        sada_c = int(_t_cen.time())
        for hr, naz_c, c1, c2, _ in prikupljeno:
            pop_c = round((1 - c1 / c2) * 100) if c2 > c1 else 0
            cur_c.execute(
                """INSERT INTO proizvodi (kljuc, naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link, azurirano)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(kljuc) DO UPDATE SET cena=excluded.cena, stara_cena=excluded.stara_cena, popust=excluded.popust, azurirano=excluded.azurirano""",
                (hr[:240], naz_c, norm_tekst(naz_c), "Market (Cenoteka)", c1, c2, pop_c, hr, sada_c)
            )
        conn_c.commit()
        cur_c.execute("SELECT naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link FROM proizvodi ORDER BY popust DESC, cena ASC")
        redovi_c = [{"n": r[0], "nn": r[1], "p": r[2], "c": r[3], "s": r[4], "d": r[5], "l": r[6]} for r in cur_c.fetchall()]
        conn_c.close()
        with open("radar_indeks.json", "w", encoding="utf-8") as f_ind:
            json.dump(redovi_c, f_ind, ensure_ascii=False)
        print(f"[CENOTEKA BAZA] Direktno upisano u radar.db i radar_indeks.json: {len(prikupljeno)} artikala!", flush=True)
    except Exception as e_db_c:
        print(f"Cenoteka DB upis info: {e_db_c}", flush=True)

def skeniraj_tehniku(baza):
    pass


def skeniraj_igracke(baza):
    pass


def skeniraj_modu(baza):
    pass


def skeniraj_putovanja(baza):
    pass


def skeniraj_dekor_i_alate(baza):
    pass

def pokreni_radar():
  ikona, soba_id, prag = "🏷️", 6, 20
  baza_tg = {}
  if os.path.exists(BAZA_FAJL):
    with open(BAZA_FAJL, "r", encoding="utf-8") as f:
      txt_f = f.read().strip(); baza_tg = json.JSONDecoder().raw_decode(txt_f)[0] if txt_f else {}

  novi_podaci = {}
  if not baza_tg.get("_welcome_korpa_v3_poslato"):
        _w_msg = (
            "👋 <b>Dobrodošli u Radar Popusta Srbija!</b>\n\n"
            "Zaboravite na lažne akcije i veštački precrtane cene. Naš sistem <b>24/7</b> prati preko <b>350.000 proizvoda</b> "
            "u <b>100+ prodavnica i 12 najvećih trgovinskih lanaca</b> u Srbiji i proverava <b>stvarnu istoriju cena u poslednjih 30 dana</b> — "
            "objavljujemo isključivo proverena sniženja. Svi linkovi vode direktno u zvanične prodavnice.\n\n"
            "📂 <b>6 GLAVNIH SOBA KANALA:</b>\n"
            "• 💄 <b>Lepota, Parfemi & Apoteka</b>\n"
            "• 👗 <b>Moda, Obuća & Sport</b>\n"
            "• 🛒 <b>Marketi, Hrana & Hemija</b>\n"
            "• 👶 <b>Bebe, Deca & Igračke</b>\n"
            "• 🏠 <b>Kuća, Kuhinja & Mali aparati</b>\n"
            "• 📱 <b>Tehnika, Auto & Alati</b>\n\n"
            "🛒 <b>PAMETNA KORPA (<code>/korpa</code>)</b>\n"
            "Pošaljite spisak namirnica u privatnoj poruci:\n"
            "👉 <code>/korpa ulje mleko jaja kafa pampers</code>\n"
            "• Odmah dobijate <b>najveću uštedu po prodavnici u tom trenutku</b> na osnovu zvaničnih dnevnih cenovnika\n"
            "• Računa pravu cenu po meri (<b>RSD/kg</b>, <b>RSD/l</b>, <b>RSD/kom</b>) i najpovoljniju kupovinu na jednom mestu\n\n"
            "🎯 <b>LIČNA STRAŽA NAD CENOM (<code>/prati</code>)</b>\n"
            "Pošaljite naziv željenog proizvoda u privatnoj poruci:\n"
            "👉 <code>/prati nike air max</code>\n"
            "• Sistem prati cenu narednih <b>7 dana</b> i odmah javlja čim padne\n\n"
            "ℹ️ <i>Pojedini linkovi u objavama su partnerski (affiliate) i pomažu dalji rad sistema, bez ikakvog uticaja na cenu za kupca. "
            "Za sva pitanja i saradnju javite se u privatnoj poruci.</i>"
        )
        if posalji_telegram(_w_msg, soba_id=None):
            baza_tg["_welcome_korpa_v3_poslato"] = True
  skeniraj_sv_mrezu(novi_podaci)
  skeniraj_djak_nsport(novi_podaci)
  skeniraj_decathlon(novi_podaci)
  skeniraj_jasmin(novi_podaci)
  skeniraj_dm(novi_podaci)
  skeniraj_bebe(novi_podaci)
  skeniraj_cenoteku(novi_podaci)
  skeniraj_tehniku(novi_podaci)
  skeniraj_igracke(novi_podaci)
  skeniraj_modu(novi_podaci)
  skeniraj_putovanja(novi_podaci)
  skeniraj_dekor_i_alate(novi_podaci)
  if not novi_podaci:
    print("Nisam uspeo da ucitam proizvode.")
    return

  broj_snizenja = 0
  for link, info in novi_podaci.items():
        if not isinstance(info, dict) or not info.get("naziv") or not info.get("cena"):
            continue
        radnja = info.get("radnja", "")
        naziv = info.get("naziv", "")
        nova_cena = info.get("cena", 0)
        valuta = info.get("valuta", "RSD")
        tag = info.get("tag", "#popust")
        _st_rec = baza_tg.get(link) if isinstance(baza_tg.get(link), dict) else {}
        _ist_c = [float(x) for x in (_st_rec.get("cene") or _st_rec.get("istorija") or []) if x]
        _med_30 = sorted(_ist_c)[len(_ist_c)//2] if _ist_c else 0
        stara_cena = max(float(_st_rec.get("cena", 0) or 0), float(_st_rec.get("stara_cena", 0) or 0), float(info.get("stara_cena", 0) or 0), _med_30)
        popust = 0
        if nova_cena < stara_cena:
            popust = round(((stara_cena - nova_cena) / stara_cena) * 100, 1)
            ikona, soba_id, prag = "🏷️", 6, 20
            if radnja == "Market (Cenoteka)" or "eponuda market" in radnja.lower():
                ikona, soba_id, prag = "🛒", 5, 15
            elif radnja in ["Jasmin", "Lilly Drogerie", "dm", "Fabuspot", "Metropoliten"]:
              ikonica, soba_id, prag = "🧴", 3, 10
            elif radnja in ["Aksa", "Dexy Co", "Menda", "Kids Land", "Junglebaby"]:
              ikonica, soba_id, prag = "🍼", 4, 10
            elif radnja in [
                                "JYSK",
                "Emmezeta",
                "Forma Ideale",
                "IKEA Srbija",
                "Lesnina XXXL",
            ]:
              ikonica, soba_id, prag = "🏠", 250, 10
            elif radnja in [
                "Tehnika (ePonuda)",
                "BC Group",
                "CT Shop",
                "Monitor",
                "Exceed",
                "Jakov Sistem",
                "VIP House",
                "Dr Techno",
                            ]:
              ikonica, soba_id, prag = "💻", 6, 20
            elif radnja in [
                "Pertini",
                "Dexy Co Igračke",
                "Kocka Kockica",
                "Lavirint",
                "Oddo Igračke",
            ]:
              ikonica, soba_id, prag = "🧸", 7, 25
            elif radnja in [
                "KonTiki",
                "Filip Travel",
                "Big Blue",
                "Travelland",
                "Argus Tours",
                "Avio karte (LowCost)",
                "Avio karte (Avio.rs)",
            ]:
              ikonica, soba_id, prag = "✈️", 8, 15
            elif radnja in [
                "Fashion & Friends",
                "Remiks",
                "XYZ Fashion",
                "Movem (Levi's/Hugo)",
                "Tom Tailor",
                "Legend",
                "P.S. Fashion",
                "Bata",
                "Obuća Metro",
                "Obuća Africa",
            ]:
              ikonica, soba_id, prag = "👗", 9, 30
            else:
              ikonica, soba_id, prag = "👟", 2, 22

            soba_id = soba_klasifikator.odredi_sobu(naziv, radnja, radnja, soba_id)
        if (soba_id == 8 and nova_cena > 0 and nova_cena <= 650) or (popust >= prag and _proveri_naucni_prag(soba_id, naziv, stara_cena, nova_cena)):
                if soba_id == 2 and globals().setdefault("_patike_krug", 0) >= 1: continue
                if soba_id == 2: globals()["_patike_krug"] = globals().get("_patike_krug", 0) + 1
                broj_snizenja += 1
                poruka = (
                f"🔥 <b>PAD CENE ({radnja}) -{popust}%</b>\n\n"
                f"{ikonica} <b>{naziv}</b>\n"
                f"❌ Stara cena: {stara_cena:,.2f} {valuta}\n"
                f"✅ Nova cena: <b>{nova_cena:,.2f} {valuta}</b>\n"
                f'👉 <a href="{link}">Pogledaj ponudu</a>\n'
            )
                posalji_telegram(poruka, soba_id, link=link)

        baza_tg[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena, "valuta": valuta, "tag": tag}
  for link, info in novi_podaci.items():
        if not isinstance(info, dict) or not info.get("naziv") or not info.get("cena"):
            continue
        if link not in baza_tg:
            baza_tg[link] = info
        if "_r_poslato" not in locals():
            _r_poslato = set(baza_tg.get("_radar_poslato", []))
            _r_po_radnji = {}
            _r_ukupno = 0
        if link not in _r_poslato and _r_ukupno < 6:
            _rad = info.get("radnja", "")
            _naz = info.get("naziv", "")
            _nov = info.get("cena", 0)
            _str = info.get("stara_cena", 0)
            _val = info.get("valuta", "RSD")
            _tag = info.get("tag", "#akcija")
            if _r_po_radnji.get(_rad, 0) < 1 and _nov >= (450 if ("Market" in _rad or "Maxi" in _rad or "Idea" in _rad or "Apoteka" in _rad) else 650):
                if "_soba2_patike" not in locals(): _soba2_patike = 0; _soba2_premijum = 0
                if _rad in ["Buzz", "Sport Vision", "Planeta Sport", "Đak Sport", "Intersport", "N Sport", "Extra Sports", "Tike", "Run n More", "Decathlon", "Tref Sport"]:
                    _nl_sp = _naz.lower()
                    if any(x in _nl_sp for x in ("carap", "čarap", "ves", "veš", "kacket", "kačket", "lopta", "rukavic", "kapa")):
                        continue
                    _je_patika = any(x in _nl_sp for x in ("patik", "cipel", "cizm", "čizm"))
                    _pop_tmp = round(((_str - _nov) / _str) * 100, 1) if _str and _str > _nov else 0
                    _je_premijum_zima = _pop_tmp >= 25 and any(x in _nl_sp for x in ("jakn", "prsluk", "ski", "skij", "pancer", "kacig", "trenerk", "duks"))
                    if _je_patika:
                        if _soba2_patike >= 2: continue
                    elif _je_premijum_zima and _soba2_premijum < 1:
                        pass
                    else:
                        _soba_override = 9
                        if _nov < 1000: continue
                        _vip_moda = ("tommy", "hilfiger", "calvin", "klein", "guess", "armani", "boss", "lacoste", "levis", "levi's", "ralph", "polo", "diesel", "replay", "liu jo", "pinko", "karl", "lagerfeld", "desigual", "superdry", "jack", "jones", "vero moda", "only", "geox", "timberland", "ugg", "steve madden", "tom tailor", "legend", "bonatti", "lisca", "movem", "sinsay")
                        if any(a in _rad.lower() for a in ("shoppster", "dognet")) and not any(b in _naz.lower() for b in _vip_moda): continue
                        _rad = _rad
                if _rad in ["Buzz", "Sport Vision", "Planeta Sport", "Đak Sport", "Intersport", "N Sport", "Extra Sports", "Tike", "Run n More", "Decathlon", "Tref Sport"]:
                    if any(x in _naz.lower() for x in ("carap", "čarap", "sorc", "šorc", "majic", "helank", "kacket", "kačket", "ranac", "torb", "ves", "veš", "kupac", "kupać", "lopta", "rukavic", "kapa")):
                        continue
                _pop = round(((_str - _nov) / _str) * 100, 1) if _str and _str > _nov else 0
                if (_pop >= 35 or (_pop >= 20 and _str >= 12000 and (_str - _nov) >= 5000)) and _str > _nov:
                    _soba, _iko = 2, "👟"
                    if _rad in ["Jasmin", "Lilly Drogerie", "dm", "Alexandar Cosmetics", "Fabuspot", "Metropoliten"]:
                        _soba, _iko = 3, chr(0x1f484)
                        if _rad in ["dm", "Jasmin", "Lilly Drogerie", "Alexandar Cosmetics", "Fabuspot", "Metropoliten"]:
                            import datetime as _dt_p
                            _bg_p = _dt_p.datetime.now(_dt_p.timezone(_dt_p.timedelta(hours=1)))
                            _klj_p = "_p15_" + _rad + "_" + _bg_p.strftime('%Y-%m-%d')
                            if _bg_p.hour not in (14, 15) or baza.get(_klj_p, 0) >= 1: continue
                            _np = _naz.lower()
                            if any(isinstance(va, (int, float)) and va > 0 and _nov >= va * 0.90 and all(w in ka.lower() for w in _np.split()[:2]) for ka, va in baza.items()): continue
                            baza[_klj_p] = 1
                            _rad = _rad + " | Podeli sobu: " + "https://t.me/radarpopusta/750"
                    elif _rad in ["Aksa", "Dexy Co", "Menda", "Kids Land", "Junglebaby"]: _soba, _iko = 4, "👶"
                    elif any(w in (_rad + " " + _naz).lower() for w in ("kolica za bebe", "dečija kolica", "decija kolica", "auto sediste", "auto sedište", "krevetac", "hranilic", "dubak", "nosiljka za bebe", "pampers", "pelene", "mustela", "abcdem", "abcdrem", "cybex", "chicco", "maxi-cosi", "peg perego", "kinderkraft", "britax", "aksa")):
                        _soba, _iko = 4, chr(0x1f476)
                        _je_pelene = any(w in _naz.lower() for w in ("pampers", "pelene", "mustela", "abcdem", "abcdrem", "maramice", "krema za bebe"))
                        if _nov < (1200 if _je_pelene else 2500): continue
                        _rad = _rad
                    elif _rad in ["Pertini", "Dexy Co Igračke", "Kocka Kockica", "Lavirint", "Oddo Igračke"]: _soba, _iko = 7, "🧸"
                    elif any(w in (_rad + " " + _naz).lower() for w in ("lego", "igračk", "igrack", "lutk", "društvena igra", "drustvena igra", "plišani", "plisani", "trotinet", "barbie", "hot wheels", "paw patrol", "playmobil", "dexy", "pertini")):
                        _soba, _iko = 7, chr(0x1f9f8)
                        if _nov < 1000: continue
                        _rad = _rad
                    elif any(w in (_rad + " " + _naz).lower() for w in ("tirendo", "autogume", "auto gume", "zimsk", "auto akumulator", "motorno ulje", "lanci za sneg", "punjac akumulatora", "kemoimpex", "beoguma", "silux", "patosnice")):
                        _soba, _iko = 271, chr(0x1f697)
                        if _nov < 1500: continue
                        _rad = _rad
                    elif any(w in (_rad + " " + _naz).lower() for w in ("tirendo", "autogume", "auto gume", "zimsk", "auto akumulator", "motorno ulje", "lanci za sneg", "punjac akumulatora", "kemoimpex", "beoguma", "silux", "patosnice")):
                        _soba, _iko = 271, chr(0x1f697)
                        if _nov < 1500: continue
                        _rad = _rad
                    elif any(w in _rad.lower() for w in ("benu", "srbotrade", "pansport", "proteini", "ogistra", "apotek")):
                        soba_id = soba_klasifikator.odredi_sobu(title, _rad, _rad, 6)
                        if _nov < 700: continue
                        _rad = _rad
                    elif any(w in _rad for w in ("Market", "Maxi", "Idea", "Katalozi", "Univerexport")):
                        _soba, _iko = 5, "🛒"
                        _rad = _rad
                    elif "Apoteka" in _rad:
                        if not any(w in _naz.lower() for w in ("la roche", "eucerin", "bioderma", "vichy", "avene", "uriage", "cerave", "omron", "mustela", "bepanthen", "curaprox")):
                            continue
                        soba_id = soba_klasifikator.odredi_sobu(title, _rad, _rad, soba_id)
                    elif _rad in ["JYSK", "Emmezeta", "Forma Ideale", "IKEA Srbija", "Lesnina XXXL", "Woby Haus", "Okov", "Uradi Sam", "Crafter", "Ikea", "Simpo", "Jysk", "Matis", "Bosch Home"]:
                        _soba, _iko = 250, "🏠"
                        if _nov < 1200: continue
                        _rad = _rad
                    elif any(w in _rad for w in ("Tehnika", "BC Group", "CT Shop", "Monitor", "Exceed", "Jakov Sist", "Atom", "Ekupi", "Makita", "Unitech", "Game Centar", "Calix")):
                        _soba, _iko = 6, chr(0x1f4bb)
                        if _nov < 1500: continue
                        _rad = _rad
                    _je_aff = "Avio karte" in _rad
                    if not _je_aff:
                        import datetime as _dt_g
                        _bg_g = _dt_g.datetime.now(_dt_g.timezone(_dt_g.timedelta(hours=1)))
                        _dan_g = _bg_g.strftime('%Y-%m-%d')
                        if not (6 <= _bg_g.hour <= 21): continue
                        if baza.get("_na_rad_" + _rad + "_" + _dan_g, 0) >= 99: continue
                        if _soba == 8 and any(w in _naz.lower() for w in ("jakna", "haljina", "farmerke", "dukserica", "patike", "cipele", "cizme", "čizme", "majica", "trenerka")): _soba, _iko = 9, "👗"
                        if any(w in _naz.lower() for w in ("skije", "pancerice", "ski jakna", "ski pantalone", "ski oprema")): _soba, _iko = 2, "👟"
                        if any(w in _naz.lower() for w in ("letnje gume", "zimske gume", "all season", "sve sezone")): _soba, _iko = 271, "🚗"
                        if baza.get("_na_soba_" + str(_soba) + "_" + _dan_g, 0) >= (6 if _soba == 250 else 4): continue
                        _ng = _naz.lower()
                        if any(isinstance(va, (int, float)) and va > 0 and _nov >= va * 0.90 and all(w in ka.lower() for w in _ng.split()[:2]) for ka, va in baza.items()): continue
                        baza["_na_rad_" + _rad + "_" + _dan_g] = 1
                        baza["_na_soba_" + str(_soba) + "_" + _dan_g] = baza.get("_na_soba_" + str(_soba) + "_" + _dan_g, 0) + 1
                    if _soba == 8:
                        _prag_put = 105 if "Avio karte" in _rad else 590
                        _cena_eur = _nov / 117.0 if _nov > 1500 else _nov
                        if _cena_eur > _prag_put or len(_naz.strip()) < 6: continue
                        _lnk = ("https://aviasales.tpo.lu/uiAcOABJ" if "Avio karte" in _rad else _lnk); _rad = _rad + " | Avio-karte (Beograd): https://aviasales.tpo.lu/uiAcOABJ | eSIM internet: https://yesim.tpo.lu/tmdcCvxN"
                        _rad = _rad
                    if _soba != 8 and not _proveri_naucni_prag(_soba, _naz, _str, _nov): continue
                    _linija_stara = f"❌ Stara cena: <s>{_str:,.0f} {_val}</s>\n" if (_pop >= 35 or (_pop >= 20 and _str >= 12000 and (_str - _nov) >= 5000)) else ""
                    _naslov_akc = f"🔥 <b>AKCIJA ({_rad}) -{_pop:.0f}%</b>" if (_pop >= 35 or (_pop >= 20 and _str >= 12000 and (_str - _nov) >= 5000)) else f"🔥 <b>IZDVAJAMO ({_rad})</b>"
                    _msg = f"{_naslov_akc}\n\n{_iko} <b>{_naz}</b>\n{_linija_stara}✅ Cena: <b>{_nov:,.0f} {_val}</b>\n👉 <a href=\"{link}\">Pogledaj ponudu</a>\n{_tag}"
                    _ok_ep, _znacka = (True, "") if _soba == 8 else proveri_eponuda_cenu(_naz, _nov)
                    if not _ok_ep and not (_pop >= 22 and _nov >= 1200): continue
                    _ust_r = f"\n💰 Ušteda: <b>{(_str - _nov):,.0f} {_val}</b>" if (_str and _str > _nov and (_str - _nov) >= 500) else ""
                    _msg = _znacka + _msg.replace("</b>\n👉", f"</b>{_ust_r}\n👉", 1)
                    if "eponuda.com" in link.lower() or len(link.rstrip("/").split("/")) <= 3:
                        continue
                    _soba, _iko = soba_klasifikator.koriguj_sobu(_rad, _naz, _soba, _rad)
                    if "_soba_override" in locals():
                        _soba = _soba_override
                        _msg = _msg.replace("👟", "👗")
                        del _soba_override
                    if _soba == 2:
                        if _nov < 2200: continue
                        _nl2 = _naz.lower()
                        _vip_sport = ("nike", "adidas", "puma", "new balance", "asics", "salomon", "under armour", "reebok", "converse", "vans", "skechers", "hoka", "mizuno", "columbia", "north face", "wolfskin", "champion", "fila", "kappa", "helly hansen", "napapijri", "merrell", "icepeak", "beosport", "gymbeam", "patike", "trenerk", "jakn", "ski", "bicikl")
                        if any(a in _rad.lower() for a in ("shoppster", "dognet")) and not any(b in _nl2 for b in _vip_sport): continue
                        _kat2 = "#patike" if any(w in _nl2 for w in ("patike", "sneaker", "air max", "pegasus", "samba", "gazelle", "ultraboost")) else ("#ski" if any(w in _nl2 for w in ("ski", "skij", "panceric", "snowboard", "brile")) else ("#bicikli" if any(w in _nl2 for w in ("bicikl", "e-bike", "ciklo", "totalbike")) else ("#jakne" if any(w in _nl2 for w in ("jakn", "prsluk", "parka", "softshell")) else ("#trenerke" if any(w in _nl2 for w in ("trenerk", "duks", "helank", "komplet")) else "#sport"))))
                        import datetime as _dt2
                        _dan2 = _dt2.datetime.now(_dt2.timezone(_dt2.timedelta(hours=1))).strftime('%Y-%m-%d')
                        if _kat2 == "#ski" and not (3000 <= _nov <= 75000): continue
                        if _kat2 == "#bicikli" and not (2500 <= _nov <= 110000): continue
                        if _pop < 20: continue
                        if _kat2 in ("#jakne", "#trenerke", "#sport") and _nov < 4500: continue
                        if globals().setdefault(f"_krug_s2_{_kat2}", 0) >= 2: continue
                        _lim2 = 6 if _kat2 == "#patike" else (4 if _kat2 in ("#jakne", "#trenerke", "#sport") else 2)
                        if baza.get("_s2_" + _kat2 + "_" + _dan2, 0) >= _lim2: continue
                        baza["_s2_" + _kat2 + "_" + _dan2] = baza.get("_s2_" + _kat2 + "_" + _dan2, 0) + 1; globals()[f"_krug_s2_{_kat2}"] = globals().get(f"_krug_s2_{_kat2}", 0) + 1
                        _naz = _kat2 + " | " + _naz
                        _rad = _rad
                    elif _soba == 2:
                        if any(x in _naz.lower() for x in ("patik", "cipel", "cizm", "čizm")): _soba2_patike += 1
                        else: _soba2_premijum += 1
                    posalji_telegram(_msg, _soba, link=link)
                    _r_poslato.add(link)
                    _r_po_radnji[_rad] = _r_po_radnji.get(_rad, 0) + 1
                    _r_ukupno += 1
                    baza_tg["_radar_poslato"] = list(_r_poslato)[-1500:]
  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
          json.dump(baza_tg, f, ensure_ascii=False, indent=2)

          pass
  dodaci.pokreni_dodatke(TOKEN, posalji_telegram, skini_stranicu, {})
  dodaci.proveri_kataloge(posalji_telegram, skini_stranicu)
  dodaci.proveri_putovanja(posalji_telegram, skini_stranicu)
          

def dopuni_iz_rezerve_48h():
    import os as _os, json as _js, time as _tm, datetime as _dt
    _fajl = "prodavnice_cene.json"
    if not _os.path.exists(_fajl):
        return
    try:
        _b = _js.load(open(_fajl, encoding="utf-8"))
    except Exception:
        return
    _sad = _tm.time()
    _sveze = [x for x in _b.get("_rezerva_ponuda_48h", []) if _sad - x.get("ts", 0) <= 86400]
    _sveze.sort(key=lambda x: (0 if x.get("is_aff") else 1, -x.get("ts", 0)))
    _dan = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=1))).strftime("%Y-%m-%d")
    _lim_mapa = _b.get(f"_dnevno_soba_{_dan}", {})
    _dop_po_sobi = {}
    _preostale = []
    for _item in _sveze:
        _sid = _item.get("soba_id")
        _sk = str(_sid or "0")
        _max_s = DNEVNI_LIMIT_SOBA.get(int(_sid) if str(_sid).isdigit() else 0, 3)
        if _lim_mapa.get(_sk, 0) < _max_s and _dop_po_sobi.get(_sk, 0) < 2:
            posalji_telegram(_item["tekst"], soba_id=_sid, link=_item.get("link"))
            _lim_mapa[_sk] = _lim_mapa.get(_sk, 0) + 1
            _dop_po_sobi[_sk] = _dop_po_sobi.get(_sk, 0) + 1
        else:
            _preostale.append(_item)
    try:
        _b2 = _js.load(open(_fajl, encoding="utf-8"))
        _b2["_rezerva_ponuda_48h"] = _preostale[-500:]
        _js.dump(_b2, open(_fajl, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass

try:
    dnevni_top.proveri_i_posalji_general(posalji_telegram)
except Exception:
    pass


    print(f"No-affiliate prodavnice status: {len(baza_is)} u bazi, krug zavrsen uredno", flush=True)


    # DOGNET_XML_JEDNOM_POZVAN
    try:
        import importlib, marketi_i_apoteke as _mia
        importlib.reload(_mia)
    except Exception as _ex_xml:
        print(f"Dognet XML napomena: {_ex_xml}", flush=True)

if __name__ == "__main__":
    pokreni_radar()
    dopuni_iz_rezerve_48h()


try:
    if os.path.exists("prodavnice_cene.json"):
        _bt = json.load(open("prodavnice_cene.json", encoding="utf-8"))
        _rez_t = _bt.get("_rezerva_ponuda_48h", [])
        import datetime as _dt_t
        _dan_t = _dt_t.datetime.now(_dt_t.timezone(_dt_t.timedelta(hours=1))).strftime("%Y-%m-%d")
        _dn_t = _bt.get(f"_dnevno_soba_{_dan_t}", {})
        if _rez_t:
            _novo_rez = []
            _posl_t = 0
            for _it in _rez_t:
                _s_it = str(_it.get("soba_id") or _it.get("soba") or "0")
                if _posl_t < 6 and _dn_t.get(_s_it, 0) < 2:
                    if posalji_telegram(_it.get("tekst", ""), soba_id=int(_s_it), link=_it.get("link"), slika=_it.get("slika")):
                        _posl_t += 1
                        _dn_t[_s_it] = _dn_t.get(_s_it, 0) + 1
                        continue
                _novo_rez.append(_it)
            _bt["_rezerva_ponuda_48h"] = _novo_rez[-120:]

        # RENTGEN MOTOR: Direktne prodavnice + reper pravilo (<= min_eponuda + 4% i popust vs trzisna medijana)
        _rentgen = {"kandidati": 0, "odbijeno_filter": 0, "odbijeno_limit_ili_duplikat": 0, "poslato_po_sobi": {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 9: 0}}
        if os.path.exists("radar_indeks.json"):
            _ukupno_danas = sum(int(v) for v in _dn_t.values())
            if _ukupno_danas < 48:
                _trziste_ref = {}
                for _lk_r, _iv_r in _bt.items():
                    if isinstance(_iv_r, dict) and _iv_r.get("naziv"):
                        _k_r = re.sub(r"[^a-z0-9čćžšđ]+", " ", _iv_r["naziv"].lower()).strip()[:28]
                        _c_r = float(_iv_r.get("cena") or 0)
                        _s_r = float(_iv_r.get("stara_cena") or 0)
                        if len(_k_r) >= 10 and _c_r > 0:
                            _trziste_ref.setdefault(_k_r, []).append(_c_r)
                            if _s_r > _c_r:
                                _trziste_ref[_k_r].append(_s_r)
                _lista_ind = []
                _vidjeni_modeli = set()
                for _lk_b, _iv_b in _bt.items():
                    if isinstance(_iv_b, dict) and _lk_b.startswith("http") and "eponuda.com" not in _lk_b.lower() and _iv_b.get("naziv"):
                        _c_cur = float(_iv_b.get("cena") or 0)
                        _k_b = re.sub(r"[^a-z0-9čćžšđ]+", " ", _iv_b["naziv"].lower()).strip()[:28]
                        if _k_b in _vidjeni_modeli:
                            continue
                        _c_lst = _trziste_ref.get(_k_b, [])
                        _ist_v = [float(x[1]) for x in (_iv_b.get("ist") or []) if isinstance(x, list) and len(x) == 2 and float(x[1] or 0) > 0]
                        _med_30d = statistics.median(_ist_v) if len(_ist_v) >= 2 else 0
                        _s_cur = max(float(_iv_b.get("stara_cena") or 0), _med_30d)
                        if _c_cur >= 120 and len(_c_lst) >= 2:
                            _min_ep = min(_c_lst)
                            _med_ep = statistics.median(_c_lst)
                            if _c_cur <= _min_ep * 1.04 and _med_ep > _c_cur * 1.15:
                                _s_cur = max(_s_cur, _med_ep)
                        if _c_cur > 0 and _s_cur > _c_cur:
                            _vidjeni_modeli.add(_k_b)
                            _lista_ind.append({"n": _iv_b.get("naziv", ""), "p": _iv_b.get("radnja", "Web Shop"), "l": _lk_b, "c": _c_cur, "s": _s_cur, "img": _iv_b.get("slika", "")})
                _pravi = []
                _zabranjeno_rez = ("ценовниц", "cenovnic", "jeftinije za", "kategorij", "promocij", "kesica", "vaucer", "poklon kartic")
                for _x in _lista_ind:
                    _n_x = str(_x.get("n") or "").strip()
                    _p_x = str(_x.get("p") or "").strip()
                    _l_x = str(_x.get("l") or "").strip()
                    _c_x, _s_x = float(_x.get("c") or 0), float(_x.get("s") or 0)
                    if len(_n_x) < 8 or not _l_x.startswith("http") or _c_x < 120 or _s_x <= _c_x:
                        _rentgen["odbijeno_filter"] += 1
                        continue
                    if any(z in _n_x.lower() or z in _p_x.lower() for z in _zabranjeno_rez):
                        _rentgen["odbijeno_filter"] += 1
                        continue
                    _pop_x = int(round((1 - _c_x / _s_x) * 100))
                    if 18 <= _pop_x <= 80:
                        _pravi.append(_x)
                    else:
                        _rentgen["odbijeno_filter"] += 1
                _rentgen["kandidati"] = len(_pravi)
                _pravi.sort(key=lambda x: _naucni_skor_artikla(x.get('n',''), x.get('p',''), x.get('c',0), x.get('s',0), 0, _bt), reverse=True)
                _top_pool = _pravi[:180]
                random.shuffle(_top_pool)
                _dop = 0
                _iskoriscene_sobe = set()
                for _it in _top_pool:
                    if _dop >= 10:
                        break
                    _naz = str(_it.get("n") or "").strip()
                    _rad = str(_it.get("p") or "Web Shop").strip()
                    _lnk = str(_it.get("l") or "").strip()
                    _cn, _cs = float(_it.get("c") or 0), float(_it.get("s") or 0)
                    _pop = int(round((1 - _cn / _cs) * 100))
                    _sid = int(soba_klasifikator.odredi_sobu(_naz, _rad, _rad, 6))
                    if _sid in _PREUSMERI_6_SOBA:
                        _sid = _PREUSMERI_6_SOBA[_sid]
                    if _sid not in (2, 3, 4, 5, 6, 7, 8, 9, 250, 271, 274, 1188) or _sid in _iskoriscene_sobe:
                        continue
                    _msg_r = f"🔥 <b>-{_pop}% | {_naz}</b>\n🏪 <b>{_rad}</b>\n✅ Akcijska cena: <b>{int(_cn):,} RSD</b>\n❌ Redovna cena: <s>{int(_cs):,} RSD</s>\n👉 <a href='{_lnk}'>Pogledaj ponudu</a>".replace(",", ".")
                    if posalji_telegram(_msg_r, slika=_it.get("img", ""), soba_id=_sid, link=_lnk):
                        _dop += 1
                        _iskoriscene_sobe.add(_sid)
                        _rentgen["poslato_po_sobi"][_sid] += 1
                    else:
                        _rentgen["odbijeno_limit_ili_duplikat"] += 1
        _dan_h = __import__("datetime").datetime.now(__import__("datetime").timezone(__import__("datetime").timedelta(hours=1))).strftime("%Y-%m-%d")
        for _lk_h, _iv_h in _bt.items():
            if isinstance(_iv_h, dict) and _lk_h.startswith("http") and float(_iv_h.get("cena") or 0) > 0:
                _ch = float(_iv_h["cena"])
                _ist = [x for x in (_iv_h.get("ist") or []) if isinstance(x, list) and len(x) == 2]
                if not _ist or _ist[-1][0] != _dan_h:
                    _ist.append([_dan_h, _ch])
                else:
                    _ist[-1][1] = min(_ist[-1][1], _ch)
                _iv_h["ist"] = _ist[-30:]
        json.dump(_bt, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if __name__ == "__main__":
            telegram_slanje.dopuni_prazne_sobe_iz_rezerve(nadji_sliku_fn=nadji_sliku)
            telegram_slanje.ispisi_rentgen()
        print(f"=== RENTGEN IZVESTAJ KRUGA === Kandidata: {_rentgen['kandidati']} | Odbijeno filter: {_rentgen['odbijeno_filter']} | Odbijeno limit/dupl: {_rentgen['odbijeno_limit_ili_duplikat']} | Poslato po sobi: {_rentgen['poslato_po_sobi']}", flush=True)
except Exception as _ex_kraj:
    print(f"RENTGEN GRESKA: {_ex_kraj}", flush=True)

# DOGNET_XML_KRAJ_RADARA
try:
    import importlib, marketi_i_apoteke as _mia_kraj
    importlib.reload(_mia_kraj)
except Exception as _ex_mia_kraj:
    print(f"Dognet XML napomena: {_ex_mia_kraj}", flush=True)
