import html as _html_esc
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from naucni_motor import izvuci_jedinicnu_cenu as _jed_cena
except Exception:
    _jed_cena = lambda n, c: None

def _cir_u_lat(s):
    m = {"а":"a","б":"b","в":"v","г":"g","д":"d","ђ":"dj","е":"e","ж":"z","з":"z","и":"i","ј":"j","к":"k","л":"l","љ":"lj","м":"m","н":"n","њ":"nj","о":"o","п":"p","р":"r","с":"s","т":"t","ћ":"c","у":"u","ф":"f","х":"h","ц":"c","ч":"c","џ":"dz","ш":"s",
         "А":"A","Б":"B","В":"V","Г":"G","Д":"D","Ђ":"Dj","Е":"E","Ж":"Z","З":"Z","И":"I","Ј":"J","К":"K","Л":"L","Љ":"Lj","М":"M","Н":"N","Њ":"Nj","О":"O","П":"P","Р":"R","С":"S","Т":"T","Ћ":"C","У":"U","Ф":"F","Х":"H","Ц":"C","Ч":"C","Џ":"Dz","Ш":"S",
         "č":"c","ć":"c","š":"s","ž":"z","đ":"dj","Č":"C","Ć":"C","Š":"S","Ž":"Z","Đ":"Dj"}
    lat = "".join(m.get(ch, ch) for ch in str(s or ""))
    brend_mapa = {
        "najk": "nike", "najki": "nike", "ajfon": "iphone", "saomi": "xiaomi", "saomija": "xiaomi",
        "bos": "bosch", "filips": "philips", "neskafe": "nescafe", "donkafe": "doncafe",
        "dzek": "jack", "dzins": "jeans", "konvers": "converse", "ribok": "reebok", "skechers": "skechers",
        "huavej": "huawei", "epol": "apple", "epl": "apple", "disel": "diesel", "geks": "geox",
        "ciko": "chicco", "pampers": "pampers", "hajneken": "heineken", "karlsberg": "carlsberg"
    }
    reci = [brend_mapa.get(r.lower(), r) for r in lat.split(" ")]
    return " ".join(reci)

def _sveze_iz_indeksa(podaci):
    import datetime as _dt
    _granica = (_dt.date.today() - _dt.timedelta(days=3)).isoformat()
    if isinstance(podaci, dict):
        return {k: v for k, v in podaci.items() if not isinstance(v, dict) or str(v.get("dt", "2000-01-01")) >= _granica}
    if isinstance(podaci, list):
        return [v for v in podaci if not isinstance(v, dict) or str(v.get("dt", "2000-01-01")) >= _granica]
    return podaci

from http.server import BaseHTTPRequestHandler
import base64, json, os, re, time, urllib.parse, urllib.request

SINONIMI = {
    "tv": ["televizor", "smart tv", "uhd", "qled"],
    "televizor": ["tv", "smart tv"],
    "patike": ["patika", "obuca"],
    "patika": ["patike"],
    "telefon": ["smartfon", "mobilni", "iphone", "galaxy", "redmi"],
    "friteza": ["air fryer", "airfryer"],
    "frizider": ["frizider", "kombinovani"],
    "masina": ["masina", "ves masina", "pranje"],
    "kafa": ["espresso", "nescafe", "jacobs", "grand"],
    "pelene": ["pelene", "pampers", "violeta", "babylove", "lumpi", "evy baby", "bambo"],
    "pampers": ["pelene", "pampers", "violeta", "babylove", "lumpi", "evy baby", "bambo"],
    "fairy": ["fairy", "deterdzent za sudove", "jar", "finish", "somat", "mer"],
    "deterdzent": ["deterdzent", "ariel", "persil", "tide", "merix", "faks", "duel", "lenor"],
}

AFFILIATE_DOMENI = (
    "dognet", "anrdoezrs", "dpbolvw", "jdoqocy", "tkqlhce", "kqzyfj",
    "tp.media", "aviasales", "yesim", "shoppster", "gymbeam", "autogume",
    "emmezeta", "hespo", "lapiel", "reserved", "mohito", "cropp", "zepter", "booking"
)

def ime_radnje(prod, link):
    p = str(prod or "").strip()
    if p and p.lower() != "web shop":
        return p
    m = re.search(r"https?://(?:www\.)?([^/]+)", str(link or ""))
    if m:
        dom = m.group(1).split(".")[0]
        return dom.upper() if len(dom) <= 4 else dom.capitalize()
    return "Web Shop"

def norm(t):
    t = str(t).lower()
    for a, b in (("č","c"),("ć","c"),("ž","z"),("š","s"),("đ","dj")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()

def aff_link(link):
    if not link:
        return ""
    l = link.lower()
    if "shoppster.rs" in l and "a_aid=" not in l:
        sep = "&" if "?" in link else "?"
        return f"{link}{sep}a_aid=radarpopusta&utm_source=dognet&utm_medium=affiliate"
    if "gymbeam.rs" in l and "a_aid=" not in l:
        sep = "&" if "?" in link else "?"
        return f"{link}{sep}a_aid=radarpopusta&utm_source=dognet&utm_medium=affiliate"
    return link

def parsiraj(txt):
    raw = re.sub(r"^/?(?:prati|trazi)\s+", "", str(txt).strip(), flags=re.I).strip()
    budzet = None
    m = re.search(r"(?:ispod|do|manje\s+od|<|<=)\s*(\d[\d\.\s]*)\s*(?:rsd|din|dinara|e|eur)?", raw, flags=re.I)
    if m:
        cifra = re.sub(r"\D", "", m.group(1))
        if cifra:
            budzet = int(cifra)
        raw = (raw[:m.start()] + " " + raw[m.end():]).strip()
    return re.sub(r"\s+", " ", raw).strip(" -–|,.").lower(), budzet

def tg_poziv(token, metod, payload):
    url = f"https://api.telegram.org/bot{token}/{metod}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=6)
        return True
    except Exception:
        return False

def upisi_zelju_github(gh_token, repo, uid, user, tr, budzet, min_cena, poslato):
    if not (gh_token and repo):
        return
    api_url = "https://api." + f"github.com/repos/{repo}/contents/zelje.json"
    headers = {"Authorization": f"token {gh_token}", "Accept": "application/vnd.github.v3+json", "User-Agent": "RadarBot"}
    try:
        req = urllib.request.Request(api_url, headers=headers)
        res = json.loads(urllib.request.urlopen(req, timeout=6).read().decode("utf-8"))
        sha = res["sha"]
        zelje = json.loads(base64.b64decode(res["content"]).decode("utf-8"))
    except Exception:
        sha = None
        zelje = {}
    klj = f"{uid}_{tr}"
    zelje[klj] = {"uid": uid, "user": user, "tr": tr, "budzet": budzet, "min_cena": min_cena, "poslato": poslato[:20], "kreirano": int(time.time()), "krug": 0}
    try:
        z_lista = json.loads(urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/main/zelje.json?t={int(time.time())}", timeout=5).read().decode("utf-8"))
        moje_z = [z for z in (z_lista if isinstance(z_lista, list) else []) if str(z.get("chat_id") or z.get("uid")) == str(uid)]
        if str(uid) != str(admin_id) and len(moje_z) >= 5:
            tg_poziv(token, "sendMessage", {"chat_id": uid, "text": "⚠️ Dostigao si maksimum od <b>5 aktivnih praćenja</b>. Obriši neko staro sa <b>/obrisi</b> pre dodavanja novog.", "parse_mode": "HTML"})
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); return
    except Exception:
        pass
    body = {"message": f"Webhook: dodata zelja {tr}", "content": base64.b64encode(json.dumps(zelje, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")}
    if sha:
        body["sha"] = sha
    try:
        req2 = urllib.request.Request(api_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="PUT")
        urllib.request.urlopen(req2, timeout=6)
    except Exception:
        pass

def pretrazi_sve(pojam, budzet):
    try:
        putanja = os.path.join(os.path.dirname(__file__), "..", "radar_indeks.json")
        with open(putanja, encoding="utf-8") as f:
            stavke = json.load(f)
    except Exception:
        return [], 0
    n_pojam = norm(pojam)
    reci = [w for w in n_pojam.split() if len(w) >= 2]
    varijante = [reci]
    if len(reci) == 1 and reci[0] in SINONIMI:
        for s in SINONIMI[reci[0]]:
            varijante.append([w for w in norm(s).split() if len(w) >= 2])

    aff, ost = [], []
    vidjeno = set()
    for it in stavke:
        c = int(it.get("c", 0))
        if budzet and c > budzet:
            continue
        nn = it.get("nn", "")
        if not any(all(w in nn for w in var) for var in varijante):
            continue
        klj = f"{it.get('p')}:{nn[:45]}"
        if klj in vidjeno:
            continue
        vidjeno.add(klj)
        lnk = aff_link(it.get("l", ""))
        radnja = ime_radnje(it.get("p", ""), lnk)
        je_aff = any(d in f"{lnk} {radnja}".lower() for d in AFFILIATE_DOMENI)
        obj = {"n": it.get("n", ""), "p": radnja, "c": c, "d": int(it.get("d", 0)), "l": lnk}
        (aff if je_aff else ost).append(obj)

    aff.sort(key=lambda x: (-x["d"], x["c"]))
    ost.sort(key=lambda x: (x["c"], -x["d"]))
    spojeno = []
    ai, oi = 0, 0
    while ai < len(aff) or oi < len(ost):
        for _ in range(10):
            if ai < len(aff):
                spojeno.append(aff[ai]); ai += 1
        for _ in range(5):
            if oi < len(ost):
                spojeno.append(ost[oi]); oi += 1
    mc = min((x["c"] for x in spojeno[:15]), default=0)
    return spojeno, mc

def sastavi_stranu(pojam, budzet, sve, strana=0):
    per_page = 15
    ukupno = len(sve)
    b_txt = f" (budžet do <b>{budzet:,} RSD</b>)".replace(",", ".") if budzet else ""
    if not sve:
        return (
            f"🔎 <b>Aktiviran lični radar za:</b> <i>{pojam}</i>{b_txt}\n\n"
            f"Trenutno u bazi nema aktivne akcije za ovaj pojam.\n"
            f"🛡️ <b>Stražarim narednih 7 dana</b> i javljam ti čim cena padne (napiši <b>stop</b> za prekid)."
        ), None

    start = strana * per_page
    kraj = min(start + per_page, ukupno)
    isecak = sve[start:kraj]
    if strana == 0:
        lin = [
            f"🏆 <b>TOP {len(isecak)} NAJBOLJIH PONUDA (od ukupno {ukupno}) ZA:</b> <i>{pojam}</i>{b_txt}",
            f"<i>Poređano po najvećim uštedama i najnižim cenama u sistemu:</i>\n"
        ]
    else:
        lin = [f"📋 <b>OSTALE PONUDE ({start+1}–{kraj} od {ukupno}) ZA:</b> <i>{pojam}</i>{b_txt}\n"]

    for idx, p in enumerate(isecak, start + 1):
        ik = "🔥 " if p["d"] >= 30 else "• "
        pt = f" (<b>-{p['d']}%</b>)" if p["d"] >= 5 else ""
        ct = f"<b>{p['c']:,} RSD</b>".replace(",", ".")
        if p["l"]:
            go_u = "https://radar-popusta." + "vercel.app/api/go?s=" + urllib.parse.quote(p["p"]) + "&u=" + urllib.parse.quote(p["l"])
            lin.append(f"{idx}. {ik}<a href=\"{go_u}\">{p['n'][:54]}</a> — {ct}{pt} <i>[{p['p']}]</i>")
        else:
            lin.append(f"{idx}. {ik}{p['n'][:54]} — {ct}{pt} <i>[{p['p']}]</i>")

    if ukupno > per_page:
        lin.append(f"\n💡 <i>Savet: suzi pretragu npr. <code>/prati {pojam} do 5000</code> ili listaj dugmićima ispod.</i>")
    lin.append("🛡️ <i>Stražarim 7 dana i javljam čim padne još niža cena (napiši <b>stop</b> za prekid).</i>")

    dugmad = []
    b_val = budzet or 0
    if strana > 0:
        dugmad.append({"text": "⬅️ Prethodnih 15", "callback_data": f"pg|{strana-1}|{b_val}|{pojam[:32]}"})
    if kraj < ukupno:
        dugmad.append({"text": f"Sledećih 15 ({kraj+1}–{min(kraj+per_page, ukupno)}) ➡️", "callback_data": f"pg|{strana+1}|{b_val}|{pojam[:32]}"})
    markup = {"inline_keyboard": [dugmad]} if dugmad else None
    return "\n".join(lin), markup

GRADOVI_IATA = {
    "milano": "MIL", "milan": "MIL", "rim": "ROM", "pariz": "PAR", "istanbul": "IST",
    "barselona": "BCN", "bec": "VIE", "beč": "VIE", "london": "LON", "frankfurt": "FRA",
    "minhen": "MUC", "cirih": "ZRH", "amsterdam": "AMS", "madrid": "MAD", "atina": "ATH",
    "larnaka": "LCA", "tivat": "TIV", "podgorica": "TGD", "dubai": "DXB", "malta": "MLA"
}

def proveri_let_uzivo(pojam):
    dest = next((kod for gr, kod in GRADOVI_IATA.items() if gr in pojam), None)
    if not dest and not any(w in pojam for w in ("let ", "avio", "avion")):
        return None
    dest = dest or "MIL"
    m_dat = re.search(r"(202\d-\d{2}-\d{2})", pojam)
    datum = m_dat.group(1) if m_dat else ""
    av_tok = os.environ.get("AVIASALES_TOKEN") or os.environ.get("TRAVELPAYOUTS_TOKEN") or ""
    ddmm = (datum[8:10] + datum[5:7]) if datum else ""
    d_url = f"https://www.aviasales.com/search/BEG{ddmm}{dest}1?marker=509346"
    cena_eur, mesec_eur = 0, 0
    if av_tok:
        try:
            tp1 = "https://" + "api." + "travelpayouts" + f".com/v1/prices/cheap?origin=BEG&destination={dest}&currency=eur&token={av_tok}"
            if datum:
                tp1 += f"&depart_date={datum[:7]}"
            r1 = json.loads(urllib.request.urlopen(urllib.request.Request(tp1, headers={"User-Agent": "RadarBot"}), timeout=4).read().decode("utf-8"))
            d_map = ((r1.get("data") or {}).get(dest) or {})
            if d_map:
                mesec_eur = min(int(x.get("price", 999999)) for x in d_map.values())
                for v in d_map.values():
                    if datum and str(v.get("departure_at", "")).startswith(datum):
                        cena_eur = int(v.get("price", 0))
                        break
        except Exception:
            pass
    return dest, datum, cena_eur, mesec_eur, d_url


def _je_market_proizvod(naziv, radnja):
    txt = f" {norm(naziv)} {norm(radnja)} "
    zabranjene_radnje = (
        "fabuspot", "alexandar", "sephora", "jasmin", "unitech", "ogistra",
        "pansport", "proteini", "autogume", "kemoimpex", "beoguma", "lavauto",
        "gama-alati", "okov", "woby", "knjizare", "vulkan", "delfi", "laguna",
        "office-shoes", "buzz", "sportvision", "planeta", "remiks", "sinsay", "tom-tailor",
        "apoteka", "benu", "drmax", "lilly", "jankovic", "laurus", "ekupi", "ценовници", "cenovnici"
    )
    if any(r in txt for r in zabranjene_radnje):
        return False

    zabranjene_reci = (
        "za lice", "za usne", "za kosu", "za telo", "za ruke", "za stopala",
        "za nokte", "za brijanje", "posle brijanja", "za suncanje", "za depilaciju",
        "ciscenje lica", "skidanje sminke", "micelarna", "tonik za", "serum ",
        "krema ", "krem ", "losion", "piling", "maskara", "puder", "karmin",
        "sjaj za", "rumenilo", "senka za", "lak za", "parfem", "toaletna voda",
        "eau de", "edp ", "edt ", "dezodorans", "antiperspirant", "sampon",
        "regenerator", "balzam za", "gel za tusiranje", "kupka ", "sapun za ruke",
        "motorno", "menjacko", "hidraulicno", "kociono", "5w30", "5w40", "10w40",
        "15w40", "0w20", "0w30", "antifriz", "tecnost za stakla", "brisa",
        "kapsule za kafu", "aparat za kafu", "mlin za kafu", "solja za", "dzezva",
        "maska za telefon", "futrola", "punjac", "kabl ", "slusalice", "patike", "jakna", "majica",
        "riblje ulje", "omega-3", "omega 3", "exomega", "a-derma", "kapsule omega", "vitamin",
        "hleb i peciva", "smrznuti proizvodi", "kucna hemija"
    )
    if any(z in txt for z in zabranjene_reci):
        return False
    return True

def _cist_naziv_marketa(radnja, naziv=""):
    r = str(radnja or "Market").strip()
    rl = r.lower()
    if "eponuda" in rl:
        nl = norm(naziv)
        for lanac in ("maxi", "idea", "roda", "lidl", "dis", "univerexport", "gomex", "aman", "vero", "metro"):
            if f" {lanac} " in f" {nl} ":
                return lanac.capitalize() if lanac != "dis" else "DIS"
        return "Marketi (reper)"
    return r

_MARKETI_KATALOG_CACHE = None
_MARKETI_INDEKS_RECI = None

import difflib, gzip

_RECNIK_NAMIRNICA = [
    "ulje", "mleko", "brasno", "secer", "jaja", "hleb", "kafa", "tunjevina",
    "deterdzent", "omeksivac", "pampers", "pelene", "cokolada", "keks", "pivo",
    "vino", "sok", "voda", "jogurt", "pavlaka", "sir", "maslac", "margarin",
    "meso", "piletina", "svinjetina", "junetina", "salama", "slanina", "kobasica",
    "virsle", "pasteta", "prsuta", "kulen", "pecenica", "mortadela", "parizer",
    "jabuke", "banane", "krompir", "paradajz", "krastavac", "luk", "paprika",
    "pomfrit", "pirinac", "testenina", "makarone", "spagete", "pasulj", "grasak",
    "sampon", "sapun", "pasta", "papir", "riba", "prasak", "kapsule", "fairy",
    "finish", "ariel", "persil", "lenor", "merix", "plazma", "milka", "nutella",
    "krem", "med", "dzem", "majonez", "kecap", "senf", "sirce", "so", "vegeta",
    "sladoled", "cips", "smoki", "grickalice", "rakija", "viski", "votka", "dzin",
    "kupka", "dezodorans", "cetkica", "maramice", "ubrusi", "folija", "kese"
]
_STOP_RECI_KORPA = {"i", "za", "od", "na", "u", "sa", "po", "kupi", "treba", "mi", "nam", "malo", "jedan", "jedna", "jedno", "kg", "l", "g", "ml", "kom"}

def _ispravi_tipfeler(rec):
    if rec in _RECNIK_NAMIRNICA or len(rec) < 4:
        return rec
    poklapanja = difflib.get_close_matches(rec, _RECNIK_NAMIRNICA, n=1, cutoff=0.76)
    return poklapanja[0] if poklapanja else rec

def _ucitaj_katalog_marketa():
    global _MARKETI_KATALOG_CACHE
    if _MARKETI_KATALOG_CACHE is not None:
        return _MARKETI_KATALOG_CACHE
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        gz_path = os.path.join(base_dir, "marketi_katalog.json.gz")
        if os.path.exists(gz_path):
            with gzip.open(gz_path, "rt", encoding="utf-8") as f:
                _MARKETI_KATALOG_CACHE = json.load(f)
                return _MARKETI_KATALOG_CACHE
        s = chr(47)
        url_mk = "https://githubusercontent.com"
        req = urllib.request.Request(url_mk, headers={"User-Agent": "RadarPopustaBot/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            _MARKETI_KATALOG_CACHE = json.loads(gzip.decompress(resp.read()).decode("utf-8", errors="ignore"))
            return _MARKETI_KATALOG_CACHE
    except Exception:
        _MARKETI_KATALOG_CACHE = []
    return _MARKETI_KATALOG_CACHE

def _pretrazi_katalog_marketa(upit):
    global _MARKETI_INDEKS_RECI
    podaci = _ucitaj_katalog_marketa()
    if not podaci:
        return []
    if _MARKETI_INDEKS_RECI is None:
        ind = {}
        for idx_i, it in enumerate(podaci):
            for tok in set(norm(it.get("n", "")).split()):
                if len(tok) >= 3:
                    ind.setdefault(tok[:4], []).append(idx_i)
        _MARKETI_INDEKS_RECI = ind

    reci = [_ispravi_tipfeler(w) for w in norm(upit).split() if len(w) >= 2 and not w.isdigit()]
    if not reci:
        return []

    kandidati_idx = None
    for w in reci:
        klj = w[:4] if len(w) >= 3 else ""
        if klj and klj in _MARKETI_INDEKS_RECI:
            skup = set(_MARKETI_INDEKS_RECI[klj])
            kandidati_idx = skup if kandidati_idx is None else (kandidati_idx & skup)

    izvor = [podaci[i] for i in kandidati_idx] if kandidati_idx is not None else podaci
    rez = []
    for it in izvor:
        naz = it.get("n", "")
        rad = it.get("p", "")
        c = int(it.get("c", 0))
        st = int(it.get("s", c))
        if c < 35 or not _je_market_proizvod(naz, rad):
            continue
        nn = norm(naz)
        if not any(w in norm(upit) for w in ("pas", "pse", "mack", "ljubim")) and any(w in nn for w in ("za pse", "za macke", "hrana za ps", "hrana za mac")):
            continue
        tokovi_nn = set(re.findall(r"[a-z0-9]+", nn))
        if any(any(isk in nn for isk in _HRANA_ISKLJUCENJA[w]) for w in reci if w in _HRANA_ISKLJUCENJA):
            continue
        if all((w in tokovi_nn or (len(w) >= 6 and any(t.startswith(w[:-1]) for t in tokovi_nn))) for w in reci):
            pop = int(round((1 - c / st) * 100)) if st > c else 0
            rez.append({"n": naz, "c": c, "d": pop, "p": rad, "u": ""})
    return rez[:60]

_BREND_ZAMENE = {
    "pampers": "pelene",
    "ariel": "deterdzent",
    "persil": "deterdzent",
    "merix": "deterdzent",
    "lenor": "omeksivac",
    "milka": "cokolada",
    "plazma": "keks",
    "nutella": "krem",
    "fairy": "deterdzent za sudove",
    "finish": "tablete za sudove",
}

_HRANA_ISKLJUCENJA = {
    "mleko": ("jogurt", "pavlak", "sir", "kefir", "cokolad", "coko", "keks", "puding", "maslac", "kajmak"),
    "kafa": ("secer", "keks", "cokolad", "mleko", "bombon", "liker"),
    "cokolada": ("mleko", "jogurt", "puding", "musli", "pahuljic", "keks", "sladoled", "napitak", "testo", "strudl", "kroasan"),
    "sir": ("testo", "pastet", "pica", "pizza", "cips", "grickalic", "keks", "namaz"),
    "jabuka": ("sok", "napitak", "nektar", "caj", "kasic", "dzem", "kompot", "pita"),
    "jabuke": ("sok", "napitak", "nektar", "caj", "kasic", "dzem", "kompot", "pita", "ovs", "kasa"),
    "piletina": ("100g", "100 g", "sos", "pastet", "supa"),
}

_OCEKIVANA_JM = {
    "mleko": "l", "jogurt": "l", "ulje": "l", "kefir": "l", "pivo": "l", "sok": "l", "voda": "l",
    "jabuka": "kg", "jabuke": "kg", "krompir": "kg", "luk": "kg", "kupus": "kg", "paradajz": "kg",
    "banana": "kg", "banane": "kg", "limun": "kg", "pomorandz": "kg",
    "piletina": "kg", "meso": "kg", "svinjetina": "kg", "junetina": "kg", "losos": "kg", "tuna": "kg",
    "sir": "kg", "kackavalj": "kg", "maslac": "kg", "brasno": "kg", "secer": "kg", "so": "kg",
    "kafa": "kg", "cokolada": "kg", "keks": "kg", "pirinac": "kg", "pasulj": "kg", "spagete": "kg", "testenin": "kg",
}

def _rang_skor_stavke(artikal, upit):
    reci = [_ispravi_tipfeler(w) for w in norm(upit).split() if len(w) >= 2 and not w.isdigit()]
    toks = re.findall(r"[a-z0-9]+", norm(artikal.get("n", "")))
    jc = _jed_cena(artikal.get("n", ""), artikal.get("c", 0))
    cena_merilo = jc[0] if jc else int(artikal.get("c", 0)) * 1000
    je_glavna = any(
        (i <= 1 and (t == w or (len(w) >= 6 and t.startswith(w[:-1]))))
        for w in reci for i, t in enumerate(toks)
    )
    jm_ok = True
    for w in reci:
        for klj, ocek_jm in _OCEKIVANA_JM.items():
            if w == klj or (len(w) >= 5 and w.startswith(klj[:5])):
                if jc and jc[1] != ocek_jm:
                    jm_ok = False
    return (0 if jm_ok else 2, 0 if je_glavna else 1, cena_merilo)

def _je_veliko_pakovanje(naziv, upit=""):
    if re.search(r"\b\d+\s*(?:kg|l)\b", upit, re.I):
        return False
    m = re.search(r"\b(\d+(?:[.,]\d+)?)\s*(kg|l)\b", naziv, re.I)
    if m:
        kol = float(m.group(1).replace(",", "."))
        if kol > 3.5:
            return True
    if re.search(r"(?:\bpolutka|\b24x|\b20x|\b12x|\b10x|\bdzak|[-\s](?:10|12|18|20|24|30)\s*kom\b)", naziv, re.I):
        return True
    return False

def izracunaj_korpu(tekst_korpe):
    cist_tekst = re.sub(r"^/?\s*(?:korpa|spisak)\b[:\s-]*", "", str(tekst_korpe or "").strip(), flags=re.I)
    cist_tekst = cist_tekst.replace(",", " ").replace(";", " ").replace("\n", " ")
    if False:
        pass
    else:
        # Ako korisnik pise bez zareza (npr. "/korpa ulje brasno jaja tunjevina hrana za pse"), pametno spajamo fraze
        cist_tekst = re.sub(r"\b(hrana\s+za\s+pse|hrana\s+za\s+macke|toalet\s+papir|pasta\s+za\s+zube|kiselo\s+mleko|prasak\s+za\s+ve[sš]|deterdzent\s+za\s+ve[sš]|omeksivac\s+za\s+ve[sš])\b", lambda m: m.group(1).replace(" ", "_"), cist_tekst, flags=re.I)
        stavke = [s.replace("_", " ").strip() for s in cist_tekst.split() if len(s.strip()) >= 2]
    if not stavke:
        return (
            "🛒 <b>KORPA RADAR — Pametni spisak za kupovinu</b>\n\n"
            "Pošalji spisak namirnica odvojen zarezom ili novim redom, npr.:\n"
            "<code>korpa kafa, mleko, ulje, pampers, deterdzent, jaja, hleb, jabuke</code>\n\n"
            "<i>Poredim zvanične cene svih trgovinskih lanaca (Maxi, Idea, Roda, Lidl, DIS, Univerexport, Gomex, Aman, Super Vero, Metro) i računam jediničnu cenu (RSD/kg, RSD/l, RSD/kom).</i>"
        )

    rezultati_stavki = []
    ukupno_naj = 0
    ukupno_ref = 0
    po_radnji_ukupno = {}
    po_radnji_pokriveno = {}

    for upit in stavke[:20]:
        sve = _pretrazi_katalog_marketa(upit)
        if not sve:
            sve = [
                x for x in pretrazi_sve(upit)[:40]
                if _je_market_proizvod(x["n"], x["p"]) and x["p"].lower() not in ("web shop", "market (cenoteka)", "(vise marketa)")
            ]
        if not sve:
            rezultati_stavki.append((upit, None))
            continue

        sve.sort(key=lambda x: _rang_skor_stavke(x, upit))
        naj_sve = sve[0]
        kucni = [x for x in sve if not _je_veliko_pakovanje(x["n"], upit)]
        if kucni:
            sve = kucni
        naj = sve[0]
        veliko_savet = None
        if naj_sve is not naj:
            jc_k = _jed_cena(naj["n"], naj["c"])
            jc_v = _jed_cena(naj_sve["n"], naj_sve["c"])
            if jc_k and jc_v and jc_v[0] <= jc_k[0] * 0.75:
                veliko_savet = naj_sve
        naj["_veliko"] = veliko_savet
        naj["_zamena"] = None
        upit_n = norm(upit)
        for br_k, kat_v in _BREND_ZAMENE.items():
            if br_k in upit_n:
                alt_sve = [x for x in _pretrazi_katalog_marketa(kat_v) if not _je_veliko_pakovanje(x["n"], kat_v)]
                if alt_sve:
                    alt_sve.sort(key=lambda x: (_jed_cena(x["n"], x["c"])[0] if _jed_cena(x["n"], x["c"]) else x["c"] * 1000))
                    alt_naj = alt_sve[0]
                    jc_orig = _jed_cena(naj["n"], naj["c"])
                    jc_alt = _jed_cena(alt_naj["n"], alt_naj["c"])
                    if jc_orig and jc_alt and jc_alt[0] <= jc_orig[0] * 0.75 and norm(alt_naj["n"]) != norm(naj["n"]):
                        naj["_zamena"] = alt_naj
                break
        rezultati_stavki.append((upit, naj))

        c_min = naj["c"]
        slicni = [x["c"] for x in sve if c_min <= x["c"] <= int(c_min * 2.2)]
        c_max = max(slicni) if slicni else c_min
        if c_max <= c_min and naj["d"] > 0:
            c_max = int(round(c_min / (1 - naj["d"] / 100.0)))
        ukupno_naj += c_min
        ukupno_ref += max(c_max, c_min)

        naj_po_r = {}
        for x in sve:
            if x["c"] < int(c_min * 0.75):
                continue
            r_ime = x["p"]
            if r_ime not in naj_po_r or x["c"] < naj_po_r[r_ime]["c"]:
                naj_po_r[r_ime] = x
        for r_ime, x in naj_po_r.items():
            po_radnji_ukupno[r_ime] = po_radnji_ukupno.get(r_ime, 0) + x["c"]
            po_radnji_pokriveno[r_ime] = po_radnji_pokriveno.get(r_ime, 0) + 1

    lin = ["🛒 <b>KORPA RADAR — Plan kupovine</b>\n"]
    pronadjeno = 0
    for idx, (upit, naj) in enumerate(rezultati_stavki, 1):
        if not naj:
            lin.append(f"{idx}. 🔎 <b>{_html_esc.escape(str(upit))}</b> — <i>nema danas na akciji</i> → <code>/prati {_html_esc.escape(str(upit))}</code>")
        else:
            pronadjeno += 1
            c_f = f"{naj['c']:,}".replace(",", ".")
            pt = f" <b>(-{naj['d']}%)</b>" if naj["d"] > 0 else ""
            _jc = _jed_cena(naj["n"], naj["c"])
            _jc_txt = f" <i>({_jc[2]})</i>" if _jc else ""
            _pop_oznaka = f" 🔥 <b>-{naj['d']}%</b>" if int(naj.get("d") or 0) >= 10 else ""
            lin.append(f"{idx}. ✅ <b>{_html_esc.escape(str(naj['n'][:42]))}</b> — <b>{c_f} RSD</b>{_pop_oznaka}{_jc_txt}{pt} • <b>{_html_esc.escape(str(naj['p']))}</b>")
            if naj.get("_veliko"):
                v_st = naj["_veliko"]
                vc_f = f"{v_st['c']:,}".replace(",", ".")
                v_jc = _jed_cena(v_st["n"], v_st["c"])
                v_jc_t = f" ({v_jc[2]})" if v_jc else ""
                lin.append(f"   ↳ 💡 <i>Na veliko: {_html_esc.escape(str(v_st['n'][:32]))} — {vc_f} RSD{v_jc_t} • {_html_esc.escape(str(v_st['p']))}</i>")
            if naj.get("_zamena"):
                z_st = naj["_zamena"]
                zc_f = f"{z_st['c']:,}".replace(",", ".")
                z_jc = _jed_cena(z_st["n"], z_st["c"])
                z_jc_t = f" ({z_jc[2]})" if z_jc else ""
                lin.append(f"   ↳ 💡 <i>Jeftinija zamena: {_html_esc.escape(str(z_st['n'][:32]))} — {zc_f} RSD{z_jc_t} • {_html_esc.escape(str(z_st['p']))}</i>")

    if pronadjeno == 0:
        lin.append("\n💡 <i>Probaj kraći naziv namirnice ili dodaj na praćenje sa</i> <code>/prati naziv</code><i>.</i>")
        return "\n".join(lin)

    usteda = max(0, ukupno_ref - ukupno_naj)
    u_naj_f = f"{ukupno_naj:,}".replace(",", ".")
    ust_f = f"{usteda:,}".replace(",", ".")
    lin.append(f"\n💰 <b>Plan A (Najniže po stavkama): {u_naj_f} RSD</b>")
    if usteda >= 50:
        lin.append(f"📉 <b>Ušteda u odnosu na najskuplji lanac: {ust_f} RSD</b>")

    if po_radnji_pokriveno:
        kandidati_r = [r for r, br in po_radnji_pokriveno.items() if br >= max(2, pronadjeno - 1)]
        if not kandidati_r:
            kandidati_r = [r for r, br in po_radnji_pokriveno.items() if br >= 2]
        if kandidati_r:
            kandidati_r.sort(key=lambda r: (po_radnji_ukupno[r] / max(1, po_radnji_pokriveno[r]), -po_radnji_pokriveno[r]))
            naj_r = kandidati_r[0]
            min_zbir = po_radnji_ukupno[naj_r]
            max_zbir = max(po_radnji_ukupno[r] for r in kandidati_r)
            lin.append("\n🏪 <b>Poređenje iste korpe po lancima:</b>")
            medalje = ["🥇", "🥈", "🥉", "4."]
            for i_r, r_naz in enumerate(kandidati_r[:4]):
                z_f = f"{po_radnji_pokriveno[r_naz]:,}".replace(",", ".")
                z_f = f"{po_radnji_ukupno[r_naz]:,}".replace(",", ".")
                razlika = po_radnji_ukupno[r_naz] - min_zbir
                raz_txt = " <i>(najjeftinija radnja)</i>" if i_r == 0 else (f" <i>(+{razlika:,} RSD)</i>".replace(",", ".") if razlika > 0 else "")
                lin.append(f"{medalje[i_r]} <b>{_html_esc.escape(r_naz)}</b> ({po_radnji_pokriveno[r_naz]}/{pronadjeno}): <b>{z_f} RSD</b>{raz_txt}")
            if max_zbir > min_zbir:
                ust_r_f = f"{(max_zbir - min_zbir):,}".replace(",", ".")
                lin.append(f"💵 <b>Ušteda izborom najjeftinije radnje: {ust_r_f} RSD</b>")

    lin.append("\n📝 <i>Zvanični dnevni cenovnici trgovinskih lanaca Srbije.</i>")
    return "\n".join(lin)

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        token = os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN") or ""
        gh_token = os.environ.get("GH_TOKEN") or ""
        repo = os.environ.get("GH_REPO") or "radarpopusta1/Radar-popusta"
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8", "ignore")
        try:
            upd = json.loads(raw)
        except Exception:
            self.send_response(200); self.end_headers(); return

        if not token:
            self.send_response(200); self.end_headers(); return

        cb = upd.get("callback_query")
        if cb:
            cb_id = cb.get("id")
            data = cb.get("data", "")
            msg = cb.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            msg_id = msg.get("message_id")
            if data.startswith("pg|") and chat_id and msg_id:
                delovi = data.split("|", 3)
                if len(delovi) == 4:
                    strana = int(delovi[1])
                    budzet = int(delovi[2]) or None
                    pojam = delovi[3]
                    sve, _ = pretrazi_sve(pojam, budzet)
                    odg, markup = sastavi_stranu(pojam, budzet, sve, strana=strana)
                    payload = {"chat_id": chat_id, "message_id": msg_id, "text": odg, "parse_mode": "HTML", "disable_web_page_preview": True}
                    if markup:
                        payload["reply_markup"] = markup
                    tg_poziv(token, "editMessageText", payload)
            tg_poziv(token, "answerCallbackQuery", {"callback_query_id": cb_id})
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); return

        msg = upd.get("message") or {}
        txt = (msg.get("text") or "").strip()
        chat = msg.get("chat") or {}
        frm = msg.get("from") or {}
        uid = frm.get("id")
        ctype = chat.get("type", "")
        user = frm.get("username") or frm.get("first_name") or "Kupac"

        if not (txt and uid):
            self.send_response(200); self.end_headers(); return

        t_low = txt.lower()
        if t_low.startswith("/statistika") and ctype == "private":
            try:
                u_st = "https://raw." + f"githubusercontent.com/{repo}/main/klikovi_statistika.json?t={int(time.time())}"
                st = json.loads(urllib.request.urlopen(u_st, timeout=5).read().decode("utf-8"))
                uk = st.get("ukupno", 0)
                radnje_s = "\n".join([f"• <b>{k}:</b> {v} klikova" for k, v in sorted(st.get("po_radnji", {}).items(), key=lambda x: -x[1])[:20]]) or "• Još nema zabeleženih klikova"
                dani_s = "\n".join([f"• {k}: <b>{v}</b>" for k, v in sorted(st.get("po_danu", {}).items(), reverse=True)[:7]]) or "• Nema podataka"
                txt_st = f"📊 <b>STATISTIKA KLIKOVA (Radar Popusta)</b>\n\n🖱️ <b>Ukupno klikova ka radnjama:</b> {uk}\n\n🏪 <b>Po prodavnicama:</b>\n{radnje_s}\n\n📅 <b>Poslednjih 7 dana:</b>\n{dani_s}"
                try:
                    pc = json.loads(urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/main/stanje_sistema.json?t={int(time.time())}", timeout=5).read().decode("utf-8"))
                    bn = pc
                    danas = time.strftime("%Y-%m-%d")
                    sobe_n = {"0":"General","1":"Patike/Sport","2":"Tehnika","3":"Kuća/Alat","4":"Auto","5":"Supermarketi","6":"Deca/Bebe","7":"Igračke","8":"Putovanja","9":"Odeća/Moda","10":"Kozmetika","11":"Knjige"}
                    sob_l = [f"• <b>{sobe_n.get(k.split('_')[2], k.split('_')[2])}:</b> {v} objava" for k, v in sorted(bn.items()) if k.startswith("_dan_") and k.endswith(danas)]
                    obj_s = chr(10)*2 + "📨 <b>OBJAVE DANAS PO SOBAMA:</b>" + chr(10) + (chr(10).join(sob_l) if sob_l else "• Još nema zabeleženih")
                except Exception:
                    obj_s = ""
                txt_st = txt_st + obj_s
            except Exception:
                txt_st = "📊 <b>STATISTIKA KLIKOVA:</b> 0 (klikni na neku ponudu iz bota da zabeleži prvi klik!)"
            tg_poziv(token, "sendMessage", {"chat_id": uid, "text": txt_st, "parse_mode": "HTML"})
        elif t_low in ("stop", "/stop") and ctype == "private":
            try:
                api_url = "https://api." + "https://github.com" + f"{repo}/contents/zelje.json"
                hdrs = {"Authorization": f"token {gh_token}", "Accept": "application/vnd.github.v3+json", "User-Agent": "RadarBot"}
                res = json.loads(urllib.request.urlopen(urllib.request.Request(api_url, headers=hdrs), timeout=6).read().decode("utf-8"))
                zelje = json.loads(base64.b64decode(res["content"]).decode("utf-8"))
                nove = {k: v for k, v in zelje.items() if str(v.get("uid")) != str(uid)}
                body = {"message": f"Webhook: stop za {uid}", "sha": res["sha"], "content": base64.b64encode(json.dumps(nove, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")}
                urllib.request.urlopen(urllib.request.Request(api_url, data=json.dumps(body).encode("utf-8"), headers=hdrs, method="PUT"), timeout=6)
            except Exception:
                pass
            tg_poziv(token, "sendMessage", {"chat_id": uid, "text": "🛑 <b>Praćenje je zaustavljeno.</b> Više nećeš dobijati obaveštenja (pošalji novi <code>/trazi ...</code> kad god poželiš).", "parse_mode": "HTML"})
        elif t_low.startswith("/start") and ctype == "private":
            pozdrav = (
                "📡 <b>Dobrodošli u Moj Radar Cena!</b>\n\n"
                "Napiši <b>prati</b> ispred proizvoda ili <b>korpa</b> ispred spiska za kupovinu:\n\n"
                "• <code>/prati nike patike</code>\n"
                "• <code>/prati televizor do 40000</code>\n"
                "• <code>/prati kafa</code>\n"
                    "• <code>korpa kafa, mleko, ulje, fairy</code> <i>(Korpa Radar)</i>\n"
                "• <code>stop</code> (za prekid praćenja)"
            )
            tg_poziv(token, "sendMessage", {"chat_id": uid, "text": pozdrav, "parse_mode": "HTML"})
        elif (
                re.sub(r"^/\s+", "/", t_low) in ("/korpa", "korpa", "/spisak", "spisak", "/kupovina", "kupovina")
                or re.sub(r"^/\s+", "/", t_low).startswith(("/korpa ", "korpa ", "/spisak ", "spisak ", "/kupovina ", "kupovina ", "korpa:", "spisak:"))
            ) and ctype == "private":
            odg_korpa = izracunaj_korpu(txt)
            tg_poziv(token, "sendMessage", {"chat_id": uid, "text": odg_korpa, "parse_mode": "HTML", "disable_web_page_preview": True})
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); return
        elif re.sub(r"^/\s+", "/", t_low).startswith(("/prati ", "/trazi ", "prati ", "trazi ")) and ctype == "private":
            pojam, budzet = parsiraj(txt)
            if len(pojam) >= 2:
                av_res = None  # Aviasales iskljucen po odluci vlasnika
                if av_res is not None:
                    dest, datum, c_eur, m_eur, d_url = av_res
                    avia_u = "https://radar-popusta." + "vercel.app/api/go?s=Aviasales&u=" + urllib.parse.quote(d_url)
                    dat_t = f" ({datum})" if datum else ""
                    if c_eur > 0:
                        c_rsd = int(c_eur * 117)
                        cena_lin = f"💰 <b>Cena za izabrani datum: {c_eur} EUR (~{c_rsd:,} RSD)</b>".replace(",", ".") + chr(10)

                    elif m_eur > 0:
                        cena_lin = f"💡 <b>Najniže u tom mesecu već od {m_eur} EUR</b> — <i>proveri tačnu cenu za tvoj datum na linku:</i>" + chr(10)
                    else:
                        cena_lin = "🔎 <i>Proveri trenutne cene po satnicama na linku ispod:</i>" + chr(10)
                    txt_av = (
                        f"✈️ <b>AVIO KARTA BEOGRAD (BEG) → {dest}{dat_t}</b>" + chr(10) + chr(10) +
                        cena_lin +
                        f"• <a href=\"{avia_u}\">Otvori ponudu i kupi kartu (Aviasales)</a>" + chr(10) + chr(10) +
                        "🛡️ <b>Stražarim narednih 7 dana</b> i javljam ti čim cena karte još padne (napiši <b>stop</b> za prekid)."
                    )
                    tg_poziv(token, "sendMessage", {"chat_id": uid, "text": txt_av, "parse_mode": "HTML", "disable_web_page_preview": True})
                    upisi_zelju_github(gh_token, repo, uid, user, f"AVIO:{dest}:{datum}", None, int(c_eur * 117) if c_eur > 0 else 0, [d_url])
                    self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); returnrn
                sve, mc = pretrazi_sve(pojam, budzet)
                odg, markup = sastavi_stranu(pojam, budzet, sve, strana=0)
                payload = {"chat_id": uid, "text": odg, "parse_mode": "HTML", "disable_web_page_preview": True}
                if markup:
                    payload["reply_markup"] = markup
                tg_poziv(token, "sendMessage", payload)
                upisi_zelju_github(gh_token, repo, uid, user, pojam, budzet, mc, [p["l"] for p in sve[:15] if p.get("l")])

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
