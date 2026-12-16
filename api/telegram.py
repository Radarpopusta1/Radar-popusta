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
    "pelene": ["pampers", "violeta"],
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
    raw = re.sub(r"^/?prati\s+", "", str(txt).strip(), flags=re.I).strip()
    budzet = None
    m = re.search(r"(?:ispod|do|manje\s+od|<|<=)\s*(\d[\d\.\s]*)\s*(?:rsd|din|dinara|e|eur)?", raw, flags=re.I)
    if m:
        cifra = re.sub(r"\D", "", m.group(1))
        if cifra:
            budzet = int(cifra)
        raw = (raw[:m.start()] + " " + raw[m.end():]).strip()
    return re.sub(r"\s+", " ", raw).strip(" -–|,.").lower(), budzet

def posalji_tg(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=6)
        return True
    except Exception:
        return False

def upisi_zelju_github(gh_token, repo, uid, user, tr, budzet, min_cena, poslato):
    if not (gh_token and repo):
        return
    api_url = f"https://api.github.com{repo}/contents/zelje.json"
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
    body = {"message": f"Webhook: dodata zelja {tr}", "content": base64.b64encode(json.dumps(zelje, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")}
    if sha:
        body["sha"] = sha
    try:
        req2 = urllib.request.Request(api_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="PUT")
        urllib.request.urlopen(req2, timeout=6)
    except Exception:
        pass

def pretrazi_indeks(repo, pojam, budzet):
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
        je_aff = any(d in f"{lnk} {it.get('p','')}".lower() for d in AFFILIATE_DOMENI)
        obj = {"n": it.get("n", ""), "p": ime_radnje(it.get("p", ""), lnk), "c": c, "d": int(it.get("d", 0)), "l": lnk}
        (aff if je_aff else ost).append(obj)

    aff.sort(key=lambda x: (-x["d"], x["c"]))
    ost.sort(key=lambda x: (x["c"], -x["d"]))
    a_iz = aff[:10]
    o_iz = ost[:5]
    if len(a_iz) < 10:
        o_iz = ost[:15 - len(a_iz)]
    elif len(o_iz) < 5:
        a_iz = aff[:15 - len(o_iz)]
    fin = (a_iz + o_iz)[:15]
    mc = min((x["c"] for x in fin), default=0)
    return fin, mc

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        token = (os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN") or "")
        gh_token = os.environ.get("GH_TOKEN", "")
        repo = os.environ.get("GH_REPO", "radarpopusta1/Radar-popusta")
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8", "ignore")
        try:
            upd = json.loads(raw)
        except Exception:
            self.send_response(200); self.end_headers(); return

        msg = upd.get("message") or {}
        txt = (msg.get("text") or "").strip()
        chat = msg.get("chat") or {}
        frm = msg.get("from") or {}
        uid = frm.get("id")
        chat_id = chat.get("id")
        ctype = chat.get("type", "")
        user = frm.get("username") or frm.get("first_name") or "Kupac"

        if not (token and txt and uid):
            self.send_response(200); self.end_headers(); return

        t_low = txt.lower()
        if t_low.startswith("/start") and ctype == "private":
            pozdrav = (
                " radar <b>Dobrodošli u Moj Radar Cena!</b>\n\n"
                "Pošaljite mi šta tražite i za <b>1 sekundu</b> izdvajam <b>Top 15 najboljih akcija</b> iz prodavnica i marketa u Srbiji + stražarim 7 dana za svaki novi pad cene:\n\n"
                "• <code>/prati nike patike</code>\n"
                "• <code>/prati televizor do 40000</code>\n"
                "• <code>/prati kafa</code>\n"
                "• <code>stop</code> (za prekid praćenja)"
            )
            posalji_tg(token, uid, pozdrav)
        elif t_low.startswith("/prati ") or (t_low.startswith("prati ") and ctype == "private"):
            pojam, budzet = parsiraj(txt)
            if len(pojam) >= 2:
                ponude, mc = pretrazi_indeks(repo, pojam, budzet)
                b_txt = f" (budžet do <b>{budzet:,} RSD</b>)".replace(",", ".") if budzet else ""
                if not ponude:
                    odg = (
                        f"🔎 <b>Aktiviran lični radar za:</b> <i>{pojam}</i>{b_txt}\n\n"
                        f"Trenutno u bazi nema aktivne akcije za ovaj pojam.\n"
                        f"🛡️ <b>Stražarim narednih 7 dana</b> i javljam ti čim cena padne (napiši <b>stop</b> za prekid)."
                    )
                else:
                    lin = [f"🎯 <b>TOP {len(ponude)} NAJBOLJIH ULOVA ZA:</b> <i>{pojam}</i>{b_txt}\n"]
                    for i, p in enumerate(ponude, 1):
                        ik = "🔥 " if p["d"] >= 30 else "• "
                        pt = f" (<b>-{p['d']}%</b>)" if p["d"] >= 5 else ""
                        ct = f"<b>{p['c']:,} RSD</b>".replace(",", ".")
                        if p["l"]:
                            lin.append(f"{i}. {ik}<a href=\"{p['l']}\">{p['n'][:56]}</a> — {ct}{pt} <i>[{p['p']}]</i>")
                        else:
                            lin.append(f"{i}. {ik}{p['n'][:56]} — {ct}{pt} <i>[{p['p']}]</i>")
                    lin.append("\n🛡️ <i>Stražarim narednih 7 dana i javljam čim padne još niža cena (napiši <b>stop</b> za prekid).</i>")
                    odg = "\n".join(lin)
                posalji_tg(token, uid, odg)
                upisi_zelju_github(gh_token, repo, uid, user, pojam, budzet, mc, [p["l"] for p in ponude if p.get("l")])

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
