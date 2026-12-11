from http.server import BaseHTTPRequestHandler
import json, os, time, base64, urllib.request, urllib.parse

BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
GH_TOKEN = os.environ.get("GH_TOKEN", "")
REPO = "Radarpopusta1/Radar-popusta"
def norm(s):
    s = str(s).lower()
    for a, b in (("š", "s"), ("č", "c"), ("ć", "c"), ("ž", "z"), ("đ", "dj")):
        s = s.replace(a, b)
    return s

def gh_get_raw(path):
    url = "https://raw." + "githubusercontent.com" + "/" + REPO + "/main/" + path
    req = urllib.request.Request(url, headers={"Authorization": f"token {GH_TOKEN}"})
    return json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))

def tg_send(chat_id, text):
    url = "https://api." + "telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true"
    }).encode("utf-8")
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=8)
    except Exception:
        pass

def gh_get_file(path):
        url = "https://api." + "github.com" + "/repos/" + REPO + "/contents/" + path

    req = urllib.request.Request(url, headers={
        "Authorization": f"token {GH_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    })
    res = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
    content = base64.b64decode(res["content"]).decode("utf-8")
    return json.loads(content), res["sha"]

def gh_put_file(path, data_obj, sha, msg):
        url = "https://api." + "github.com" + "/repos/" + REPO + "/contents/" + path


    encoded = base64.b64encode(json.dumps(data_obj, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
    payload = json.dumps({"message": msg, "content": encoded, "sha": sha}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="PUT", headers={
        "Authorization": f"token {GH_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    })
    urllib.request.urlopen(req, timeout=8)

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        msg = body.get("message") or {}
        tekst = str(msg.get("text", "")).strip()
        chat = msg.get("chat") or {}
        kor = msg.get("from") or {}
        uid = kor.get("id")
        naziv_k = kor.get("username") or kor.get("first_name") or str(uid)

        if chat.get("type") == "private" and uid and tekst:
            t_low = tekst.lower()
            if t_low == "/start":
                tg_send(uid, "👋 Dobrodošli u <b>Moj Radar Cena</b>!\n\nPošaljite <b>/prati naziv proizvoda</b> (npr. <code>/prati busilica</code>) i odmah ću proveriti bazu i javljati vam nove akcije.\nZa prekid pošaljite <b>/stop</b>.")
            elif t_low == "/stop" or t_low.startswith("/stop "):
                try:
                    zelje, sha = gh_get_file("zelje.json")
                    meta = t_low.replace("/stop", "").strip()
                    obrisano = []
                    for k in list(zelje.keys()):
                        if zelje[k].get("uid") == uid and (not meta or meta in zelje[k].get("tr", "")):
                            obrisano.append(zelje[k].get("tr", ""))
                            del zelje[k]
                    if obrisano:
                        gh_put_file("zelje.json", zelje, sha, f"Stop pracenje: {naziv_k}")
                        tg_send(uid, f"🛑 Prekinuto praćenje za: <b>{', '.join(obrisano)}</b>")
                    else:
                        tg_send(uid, "Nemate aktivnih praćenja pod tim nazivom.")
                except Exception:
                    tg_send(uid, "Greška pri odjavi, pokušajte ponovo.")
            elif t_low.startswith("/prati "):
                tr = tekst[7:].strip().lower()
                if len(tr) >= 2:
                    try:
                        baza = gh_get_raw("prodavnice_cene.json")
                        zelje, sha = gh_get_file("zelje.json")
                        reci = [w for w in norm(tr).replace("/", " ").split() if len(w) >= 2]
                        nadjeni = []
                        for lnk, info in baza.items():
                            if not isinstance(info, dict) or not str(lnk).startswith("http"):
                                continue
                            naz = str(info.get("naziv", ""))
                            rad = str(info.get("radnja", ""))
                            nova = float(info.get("cena", 0) or 0)
                            stara = float(info.get("stara_cena", 0) or 0)
                            if nova <= 0 or not naz:
                                continue
                            nl = (naz + " " + rad)
                            if all(w in nl for w in reci):
                                pop = int(round(((stara - nova) / stara) * 100)) if stara > nova else 0
                                nadjeni.append((pop, rad, naz, stara, nova, lnk))
                        nadjeni.sort(key=lambda x: -x[0])
                        izabrani = nadjeni[:5]
                        poslato_linkovi = [x[5] for x in izabrani]
                        klj_z = f"{uid}_{tr}"
                        zelje[klj_z] = {
                            "uid": uid,
                            "user": naziv_k,
                            "tr": tr,
                            "kreirano": time.time(),
                            "poslato": poslato_linkovi
                        }
                        gh_put_file("zelje.json", zelje, sha, f"Nova zelja: {tr}")
                        if izabrani:
                            tg_send(uid, f"✅ Aktivirano praćenje za <b>{tr}</b>! Evo {len(izabrani)} najboljih ponuda odmah iz baze:")
                            for pop, rad, naz, stara, nova, lnk in izabrani:
                                c_txt = f"<s>{int(stara)}</s> ➡️ <b>{int(nova)} RSD</b> (-{pop}%)" if stara > nova else f"<b>{int(nova)} RSD</b>"
                                tg_send(uid, f"🔥 <b>{rad}</b>\n{naz[:95]}\n💰 {c_txt}\n👉 <a href=\"{lnk}\">Pogledaj ponudu</a>")
                        else:
                            tg_send(uid, f"✅ Aktivirano praćenje za <b>{tr}</b>! Trenutno nema u bazi, ali javljam čim se pojavi na akciji.")
                    except Exception:
                        tg_send(uid, "✅ Zahtev je zabeležen, proveravam bazu...")

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
