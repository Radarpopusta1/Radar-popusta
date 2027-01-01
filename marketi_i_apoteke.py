import soba_klasifikator as _sk_ma
import barkod_prevodilac
import os, signal
import time as _time
_START_TS = _time.monotonic()
if hasattr(signal, "SIGALRM"):
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(TimeoutError("XML timeout")))
    signal.alarm(270)
import gzip, html, json, os, random, re, subprocess, urllib.parse, urllib.request
import datetime as _dt
from pravila import BRENDOVI, SR_HITOVI, parsiraj_cenu
from soba_klasifikator import odredi_sobu, je_validan_naziv_za_objavu as _sk_validan

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"

def izvuci_tag(blok, imena):
    for ime in imena:
        m = re.search(rf"<(?:[a-zA-Z0-9_]+:)?{ime}\b[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</(?:[a-zA-Z0-9_]+:)?{ime}>", blok, re.I | re.S)
        if m and m.group(1).strip():
            return html.unescape(m.group(1).strip())
    return ""

def deal_score(naslov, stara, nova, link, soba):
    nl = str(naslov).lower()
    pop = round((1 - nova / stara) * 100) if stara > nova > 0 else 30
    s = random.uniform(0, 10)
    if any(a in str(link).lower() for a in ("shoppster","gymbeam","autogume","tirendo","dognet","tpo.lu")): s += 45
    if any(b in nl for b in BRENDOVI): s += 90
    if any(h in nl for h in SR_HITOVI): s += 35
    if 2500 <= nova <= 45000: s += 25
    if int(soba) in (274, 750, 4, 7, 1188, 271, 6, 250, 2): s += 20
    ust = (stara - nova) if stara > nova else 0
    if ust >= 15000: s += 60
    elif ust >= 8000: s += 35
    elif ust >= 3000: s += 15
    return s + round(int(pop) * 1.2)

def posalji_tg(tekst, soba=None, link=None, slika=None, **kwargs):
    try:
        import radar as _rad_m
        return _rad_m.posalji_telegram(tekst, soba_id=soba, link=link, slika=slika)
    except Exception:
        return False

def pokreni():
    import radar as _rad_m
    _h_sr = (_dt.datetime.utcnow().hour + 1) % 24
    if _h_sr >= 22 or _h_sr < 6:
        print("TIHI NOCNI REZIM (23:00-07:00h): preskacem XML slanje.")
        return

    _pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    poslato = set(_pc.get("_xml_poslato", []))
    ukupno = 0
    stat = {"kandidati": 0, "ep_odbijeno": 0, "prag_odbijeno": 0, "limit_odbijeno": 0}
    PRAGOVI = {5:(150,10,6), 6:(2000,20,6), 2:(2000,28,6), 9:(1500,28,6), 750:(800,25,6), 250:(1500,22,6), 4:(1000,20,6), 7:(800,25,6), 1188:(1500,20,6), 274:(600,20,6), 271:(1200,15,6), 5:(150,20,6), 8:(1500,15,6)}
    PLAFONI = {5:15000, 2:18000, 750:15000, 9:16000, 274:12000, 271:18000, 4:32000, 7:20000, 250:48000, 1188:45000, 6:90000, 5:6000, 8:69000}

    for linija in open("feed_urlovi.txt", encoding="utf-8"):
        linija = linija.strip()
        if not linija or linija.startswith("#") or "|" not in linija:
            continue
        delovi = linija.split("|")
        radnja, url = delovi[0].strip(), delovi[1].strip()
        def_soba = int(delovi[2].strip()) if len(delovi) > 2 and delovi[2].strip().isdigit() else 6
        try:
            tmp = "feed_trenutni.xml"
            if os.path.exists(tmp): os.remove(tmp)
            subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "-o", tmp, url], check=True)
            raw = open(tmp, "rb").read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            tekst = raw.decode("utf-8", errors="ignore")
            blokovi = re.findall(r"<(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)\b[^>]*>.*?</(?:[a-zA-Z0-9_]+:)?(?:item|entry|SHOPITEM|product|offer)>", tekst, re.I | re.S)
            print(f"{radnja} ucitano artikala: {len(blokovi)}", flush=True)

            kandidati = []
            for b in blokovi:
                naslov = izvuci_tag(b, ["title", "productname", "name"])
                link = izvuci_tag(b, ["link", "url"])
                slika = izvuci_tag(b, ["image_link", "mainImage", "imgurl", "image"])
                kat = izvuci_tag(b, ["product_type", "fileUnder", "google_product_category", "categorytext"])
                if not naslov or not link:
                    continue
                reg = parsiraj_cenu(izvuci_tag(b, ["regularPrice", "regular_price", "old_price", "price_before_discount"]))
                pr = parsiraj_cenu(izvuci_tag(b, ["price", "price_vat"]))
                sale = parsiraj_cenu(izvuci_tag(b, ["sale_price", "clubPrice", "price_vat", "discount_price", "special_price"]))
                if reg > pr > 0: stara, nova = reg, pr
                elif pr > sale > 0: stara, nova = pr, sale
                else: stara, nova = 0.0, pr

                if nova <= 0:
                    continue
                soba = odredi_sobu(naslov, kat, "", def_soba); tag = "#akcija"
                kljuc = f"{radnja}:{naslov[:45]}:{int(nova)}"
                if kljuc in poslato:
                    continue

                je_guma = (soba in (271, 274) and any(r in naslov.lower() for r in ("r15","r16","r17","r18")) and 4500 <= nova <= 16500)
                if je_guma and stara <= nova:
                    pop, stara = 25, 0.0
                elif stara > nova and stara <= nova * 3.5:
                    pop = round((1 - nova / stara) * 100)
                    if not barkod_prevodilac.je_validan_naziv_za_objavu(naslov) or not _sk_validan(naslov):
                        continue
                    if pop < (10 if soba == 5 else 15) or pop > 82:
                        continue
                else:
                    continue

                sc = deal_score(naslov, stara, nova, link, soba)
                kandidati.append((sc, pop, naslov[:95], stara, nova, link, slika, soba, tag, kljuc, je_guma))

            kandidati.sort(key=lambda x: x[0], reverse=True)
            stat["kandidati"] += len(kandidati)

            po_sobi_kand = {}
            for sc, pop, naslov, stara, nova, link, slika, soba, tag, kljuc, je_guma in kandidati:
                if ukupno >= 20:
                    break
                min_c, _, max_k = PRAGOVI.get(soba, (1200, 20, 6))
                je_br = any(b in naslov.lower() for b in BRENDOVI)
                min_p = 10 if soba == 5 else 20
                if nova < min_c or nova > PLAFONI.get(soba, 48000) or pop < min_p or po_sobi_kand.get(soba, 0) >= max_k:
                    continue
                if not je_guma and not _rad_m._proveri_naucni_prag(soba, naslov, stara, nova):
                    stat["prag_odbijeno"] += 1
                    continue
                if soba in (8, 271, 274) or je_guma:
                    ok_ep, znacka = True, ""
                else:
                    kratak = " ".join(re.sub(r"\b[A-Z0-9]{6,}\b", "", naslov).split()[:4]) or naslov
                    ok_ep, znacka = _rad_m.proveri_eponuda_cenu(kratak, nova)
                if not ok_ep and not (pop >= 22 and nova >= 1200):
                    stat["ep_odbijeno"] += 1
                    continue

                if stara > nova:
                    usteda = stara - nova
                    cena_txt = f"❌ Stara cena: <s>{stara:,.0f} RSD</s>\n✅ Nova cena: <b>{nova:,.0f} RSD</b>\n💰 Ušteda: <b>{usteda:,.0f} RSD</b>".replace(",", ".")
                    naslov_pop = f"-{pop}%"
                else:
                    cena_txt = f"✅ Akcijska cena: <b>{nova:,.0f} RSD</b>".replace(",", ".")
                    naslov_pop = "TOP CENA"

                msg = f"{znacka}🔥 <b>PAD CENE ({radnja}) {naslov_pop}</b>\n\n📦 <b>{naslov}</b>\n{cena_txt}\n👉 <a href=\"{link}\">Pogledaj ponudu</a>\n{tag}"
                if _rad_m.posalji_telegram(msg, soba_id=soba, link=link, slika=slika or None):
                    poslato.add(kljuc)
                    po_sobi_kand[soba] = po_sobi_kand.get(soba, 0) + 1
                    ukupno += 1
                else:
                    stat["limit_odbijeno"] += 1
                    try:
                        _rez_l = _pc.get("_rezerva_ponuda_48h", [])
                        if not any(x.get("link") == link for x in _rez_l):
                            _rez_l.append({"tekst": msg, "soba_id": soba, "link": link, "slika": slika or None, "ts": int(_dt.datetime.now().timestamp()), "is_aff": True})
                            _pc["_rezerva_ponuda_48h"] = _rez_l[-120:]
                    except Exception:
                        pass
        except Exception as e:
            print(f"{radnja} info: {e}", flush=True)

    _pc = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    _pc["_xml_poslato"] = list(poslato)[-4000:]
    json.dump(_pc, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"DOGNET XML POSLATO: {ukupno} | Statistika: {stat}", flush=True)

pokreni()

try:
    import json as _j, os as _o
    _br_m = len(_j.load(open("marketi_danas.json", encoding="utf-8"))) if _o.path.exists("marketi_danas.json") else 0
    print(f"Marketi CSV indeks status: {_br_m} ucitanih stavki", flush=True)
except Exception as _em:
    print(f"Marketi i barkod cenovnici status: aktivno ({_em})", flush=True)


def posalji_vrhunske_markete_soba5():
    import gzip, json, os, re, statistics
    if not os.path.exists("marketi_katalog.json.gz"):
        return
    try:
        mk = json.load(gzip.open("marketi_katalog.json.gz", "rt", encoding="utf-8"))
    except Exception:
        return
    grupe = {}
    for x in mk:
        if not isinstance(x, dict):
            continue
        naz = str(x.get("n") or "").strip()
        lanac = str(x.get("p") or "").strip()
        cena = float(x.get("c") or 0)
        if len(naz) < 6 or not lanac or cena < 60 or cena > 15000:
            continue
        klj = re.sub(r"[^a-z0-9čćžšđ]+", " ", naz.lower()).strip()
        if len(klj) < 6:
            continue
        grupe.setdefault(klj, []).append((cena, lanac, naz))

    kandidati = []
    for klj, lista in grupe.items():
        if len(lista) < 3:
            continue
        lista.sort(key=lambda t: t[0])
        min_c, best_lanac, best_naz = lista[0]
        med_c = statistics.median([t[0] for t in lista])
        if med_c > min_c * 1.20 and min_c >= med_c * 0.35:
            popust = int(round((1.0 - (min_c / med_c)) * 100))
            if 18 <= popust <= 65:
                kandidati.append((popust, min_c, int(round(med_c)), best_lanac, best_naz, klj))

    kandidati.sort(key=lambda t: (t[0], t[2] - t[1]), reverse=True)
    poslato = 0
    for popust, min_c, med_c, lanac, naz, klj in kandidati[:40]:
        if poslato >= 2:
            break
        tekst = (
            f"🛒 <b>-{popust}% | {lanac} — {naz}</b>\n"
            f"💰 Akcijska cena: <b>{int(round(min_c)):,} RSD</b> (u ostalim lancima ~{med_c:,} RSD)\n"
            f"📍 Zvanični cenovnik trgovinskih lanaca (Srbija)"
        ).replace(",", ".")
        if posalji_telegram(tekst, soba_id=5):
            poslato += 1

try:
    posalji_vrhunske_markete_soba5()
except Exception as _em:
    print('Marketi soba 5 info:', _em, flush=True)

try:
    import telegram_slanje as _ts_kraj
    if hasattr(_ts_kraj, "dopuni_prazne_sobe_iz_rezerve"):
        _ts_kraj.dopuni_prazne_sobe_iz_rezerve()
except Exception as _erz:
    print("Rezerva 12h kraj info:", _erz, flush=True)
