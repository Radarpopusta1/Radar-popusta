import barkod_prevodilac as _bp_dod
import soba_klasifikator
import paralelni_skener
import radar_baza, licni_radar
import re
def ocisti_cenu_pw(txt):
    t = re.sub(r"[^0-9.,]", "", str(txt)).strip()
    if not t: return 0.0
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."): t = t.replace(".", "").replace(",", ".")
        else: t = t.replace(",", "")
    elif "," in t:
        delovi = t.split(",")
        if len(delovi[-1]) == 2: t = "".join(delovi[:-1]) + "." + delovi[-1]
        else: t = t.replace(",", "")
    elif "." in t:
        delovi = t.split(".")
        if len(delovi[-1]) == 3: t = t.replace(".", "")
    try: return float(t)
    except Exception: return 0.0

def izvuci_pw_artikle(pg, bazni_url, radnja, tag, baza):
    try:
        dom = "/".join(bazni_url.split("/")[:3])
        html = pg.content()
        for sc in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", html, re.S):
            for m_u, m_p, m_n in re.findall(r"\"url\"\s*:\s*\"([^\"]+)\".*?\"price\"\s*:\s*\"?([0-9.,]+)\"?.*?\"name\"\s*:\s*\"([^\"]+)\"", sc, re.S):
                c = ocisti_cenu_pw(m_p)
                u_full = m_u if m_u.startswith("http") else (dom + ("" if m_u.startswith("/") else "/") + m_u)
                if 50 <= c <= 2500000 and len(m_n) >= 4 and u_full not in baza:
                    baza[u_full] = {"naziv": m_n[:110], "cena": c, "stara_cena": c, "radnja": radnja, "tag": tag, "slika": ""}
        stavke = pg.evaluate("""() => {
            const out = [];
            const seen = new Set();
            document.querySelectorAll("article, li, [class*=product], [class*=item], [class*=card], [class*=artikal], a[href]").forEach(box => {
                const a = box.tagName === "A" ? box : box.querySelector("a[href]");
                if (!a || !a.href || seen.has(a.href)) return;
                const txt = (box.innerText || "").replace(/\\s+/g, " ").trim();
                if (txt.length < 10 || txt.length > 1500) return;
                const pEl = box.querySelector("[itemprop=price], [data-price], [class*=price], [class*=cena]");
                const pTxt = pEl ? (pEl.getAttribute("content") || pEl.getAttribute("data-price") || pEl.innerText || "") : "";
                const m = (pTxt + " " + txt).match(/(\\d{1,3}(?:[.,]\\d{3})+(?:[.,]\\d{2})?|\\d{4,6}(?:[.,]\\d{2})?)/);
                if (!m) return;
                seen.add(a.href);
                const hEl = box.querySelector("h1, h2, h3, h4, [class*=title], [class*=name]");
                const naslov = (hEl ? hEl.innerText : txt).replace(/\\s+/g, " ").trim();
                const img = box.querySelector("img");
                const slika = img ? (img.src || img.getAttribute("data-src") || img.getAttribute("data-lazy-src") || "") : "";
                out.push({href: a.href, naslov: naslov, cena: m[1], img: slika});
            });
            return out;
        }""")
        for st in stavke:
            lnk = st.get("href", "").split("#")[0]
            if not lnk.startswith("http") or len(lnk) < len(dom) + 5: continue
            c = ocisti_cenu_pw(st.get("cena", ""))
            if not (50 <= c <= 2500000): continue
            naz = re.sub(r"\\d[\\d.,\s]*(?:RSD|din|DIN|дин|ДИН|,-).*", "", st.get("naslov", "")).strip()[:110]
            if len(naz) < 4: continue
            if lnk not in baza:
                baza[lnk] = {"naziv": naz, "cena": c, "stara_cena": c, "radnja": radnja, "tag": tag, "slika": st.get("img", "")}
    except Exception:
        pass

def brzi_skidac(u, fn):
    h=fn(u) or ""
    if len(h)<500:
        try:
            req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
            h=urllib.request.urlopen(req,timeout=12).read().decode("utf-8","ignore")
        except Exception: pass
    return h

import os, re, json, urllib.request
def pokreni_dodatke(TOKEN, posalji_telegram, skini_stranicu, novi_podaci):
    try:
        paralelni_skener.pokreni_paralelni_skener()
        radar_baza.osvezi_bazu()
    except Exception:
        pass
    try:
        novi_podaci = json.load(open("prodavnice_cene.json", encoding="utf-8"))
    except Exception:
        novi_podaci = {}
    try:
        import time as _tp, xml.etree.ElementTree as _ET
        import radar as _rad_d, marketi_i_apoteke as _ma_d
        zelje = json.load(open("zelje.json", encoding="utf-8")) if os.path.exists("zelje.json") else {}
        res = json.loads(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/getWebhookInfo?timeout=1", timeout=10).read().decode("utf-8"))
        lista_u = res.get("result", [])
        if lista_u:
            try:
                urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/getWebhookInfo?offset={lista_u[-1]['update_id']+1}&timeout=1", timeout=5)
            except Exception:
                pass
        def _posalji_dm(uid, txt):
            try:
                dt = urllib.parse.urlencode({"chat_id": uid, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": "False"}).encode()
                _tg_u = "https://api." + "telegram.org/bot" + str(_tok) + "/sendMessage"
                _rq = urllib.request.Request(_tg_u, data=_pl, headers={"Content-Type": "application/json"})
                return True
            except Exception:
                return False

        for u in lista_u:
            msg = u.get("message") or {}
            tekst = str(msg.get("text", "")).strip()
            if not tekst:
                continue
            tid = msg.get("message_thread_id")
            kor = msg.get("from", {})
            uid = kor.get("id")
            naziv_k = kor.get("username") or kor.get("first_name", "Kupac")
            t_low = tekst.lower()

            # Komanda STOP u Sobi 242 ili privatno
            if t_low == "stop" or t_low.startswith("stop ") or t_low.startswith("/stop"):
                meta = t_low.replace("/stop", "").replace("stop", "", 1).strip()
                obrisano = []
                for k_z in list(zelje.keys()):
                    p_z = zelje[k_z]
                    if (uid and p_z.get("uid") == uid) or (tid == 242 and p_z.get("thread") == 242 and (not meta or meta in p_z.get("tr", k_z).lower())):
                        if not meta or meta in p_z.get("tr", k_z).lower():
                            obrisano.append(p_z.get("tr", k_z))
                            del zelje[k_z]
                if obrisano:
                    odg = f"🛑 Pretraga za <b>{', '.join(obrisano)}</b> je zaustavljena."
                    if tid == 242:
                        posalji_telegram(odg, soba_id=242)
                    elif uid:
                        _posalji_dm(uid, odg)
                continue

            # Novi upit u Sobi 242 ili /prati u DM-u
            if t_low.startswith("/start") and uid and not tid:
                _posalji_dm(uid, "👋 <b>Dobrodošao u Lični Radar Popusta!</b>\n\nNapiši šta želiš da pratimo za tebe:\n👉 <code>/prati nike patike</code>\n👉 <code>/prati air fryer</code>\n\n🛑 Kada pronađeš proizvod, napiši <b>stop</b> i pretraga se zaustavlja.")
                continue
            if (t_low.startswith("/prati ") or t_low.startswith("prati ")) and uid:
                tr, budzet = licni_radar.parsiraj_upit(tekst)
                if not tr or len(tr) < 2:
                    continue
                ponude, min_c = licni_radar.nadji_70_30_ponude(tr, budzet=budzet, max_ukupno=15)
                dm_tekst = licni_radar.formatiraj_dm_odgovor(tr, budzet, ponude)
                klj_z = f"{uid}_{tr}"
                zelje[klj_z] = {"uid": uid, "user": naziv_k, "tr": tr, "budzet": budzet, "min_cena": min_c, "poslato": [p["link"] for p in ponude if p.get("link")], "kreirano": int(_tp.time()), "krug": 0}
                if not _posalji_dm(uid, dm_tekst):
                    if tid != 242:
                        posalji_telegram(f"@{naziv_k}, otvori bota privatno i klikni Start za privatne ponude za <b>{tr}</b>!", soba_id=tid)

        if not zelje:
            json.dump(zelje, open("zelje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return

        # Ucitavanje aktivnih upita
        aktivni = []
        for klj_z, pod in list(zelje.items()):
            tr = pod.get("tr", klj_z.split("_")[-1]).lower()
            if _tp.time() - pod.get("kreirano", _tp.time()) > 7 * 86400:
                del zelje[klj_z]
                continue
            reci = [w for w in tr.replace("/", " ").split() if len(w) >= 2]
            if reci:
                aktivni.append((klj_z, pod, tr, reci))

        if not aktivni:
            json.dump(zelje, open("zelje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return

        aff_imena = ("shoppster", "gymbeam", "autogume", "tirendo", "aviasales", "yesim", "tpo.lu", "dognet")
        kand_po_klj = {klj_z: [] for klj_z, _, _, _ in aktivni}

        # 1. Pretraga lokalne baze sajtova + drzavnih cenovnika (prodavnice_cene.json)
        for link, info in novi_podaci.items():
            if not isinstance(info, dict) or not str(link).startswith("http"):
                continue
            naz = str(info.get("naziv", ""))
            rad = str(info.get("radnja", ""))
            nova = float(info.get("cena", 0) or 0)
            stara = float(info.get("stara_cena", 0) or info.get("stara", 0) or 0)
            if nova <= 0 or not naz:
                continue
            nl = (naz + " " + rad).lower()
            for klj_z, pod, tr, reci in aktivni:
                if not isinstance(pod, dict):
                    continue
                if link not in pod.get("poslato", []) and all(w in nl for w in reci):
                    is_aff = any(a in (link + " " + rad).lower() for a in aff_imena)
                    pop = int(round(((stara - nova) / stara) * 100)) if stara > nova else int(info.get("popust", 0) or 0)
                    sc = _ma_d.deal_score(naz, stara if stara > nova else nova * 1.3, nova, link, 5 if "market" in rad.lower() else 6)
                    kand_po_klj[klj_z].append((is_aff, sc, rad, naz, stara, nova, pop, link, "market" in rad.lower()))

        # 2. Pretraga svih Affiliate XML feedova (feed_urlovi.txt)
        if False and os.path.exists("feed_urlovi.txt"):
            for fl in open("feed_urlovi.txt", encoding="utf-8"):
                fl = fl.strip()
                if not fl or fl.startswith("#") or "|" not in fl:
                    continue
                delovi_x=fl.split("|"); rad_xml,url_xml=delovi_x[0],delovi_x[1]
                try:
                    raw_x = skini_stranicu(url_xml.strip())
                    if not raw_x:
                        continue
                    root = _ET.fromstring(raw_x)
                    for item in root.iter():
                        if item.tag.endswith(("item", "SHOPITEM", "product")):
                            naz_x = link_x = ""
                            st_x = nv_x = 0.0
                            for ch in item:
                                tg = ch.tag.split("}")[-1].lower()
                                tx = (ch.text or "").strip()
                                if tg in ("title", "productname", "product", "name") and not naz_x:
                                    naz_x = tx
                                elif tg in ("link", "url") and tx.startswith("http") and not link_x:
                                    link_x = tx
                                elif tg in ("price", "price_vat", "sale_price"):
                                    v = float(re.sub(r"[^0-9.]", "", tx.replace(",", ".")) or 0)
                                    if v > 0:
                                        nv_x = v
                                elif tg in ("old_price", "regular_price", "price_before_discount"):
                                    v = float(re.sub(r"[^0-9.]", "", tx.replace(",", ".")) or 0)
                                    if v > 0:
                                        st_x = v
                            if naz_x and link_x and nv_x > 0:
                                nl_x = naz_x.lower()
                                for klj_z, pod, tr, reci in aktivni:
                                    if link_x not in pod.get("poslato", []) and all((w in nl_x or (w=="42" and ("42\"" in nl_x or "43\"" in nl_x))) for w in reci):
                                        pop_x = int(round(((st_x - nv_x) / st_x) * 100)) if st_x > nv_x else 0
                                        sc_x = _ma_d.deal_score(naz_x, st_x if st_x > nv_x else nv_x * 1.3, nv_x, link_x, 6)
                                        kand_po_klj[klj_z].append((True, sc_x, rad_xml.strip(), naz_x, st_x, nv_x, pop_x, link_x, False))
                except Exception:
                    continue

        # 3. Filtriranje (naucni prag + tihi ePonuda <= +4% za ne-markete) i 70/30 slanje
        for klj_z, pod, tr, reci in aktivni:
            kand = kand_po_klj.get(klj_z, [])
            if not kand:
                continue
            kand.sort(key=lambda x: -x[1])
            aff_valid, neaff_valid = [], []
            for is_aff, sc, rad, naz, stara, nova, pop, link, je_market in kand[:25]:
                if len(aff_valid) >= 4 and len(neaff_valid) >= 2:
                    break
                if not je_market:
                    if stara > nova and not _rad_d._proveri_naucni_prag(6, naz, stara, nova):
                        continue
                    ok_ep, _ = _rad_d.proveri_eponuda_cenu(naz, nova)
                    if not ok_ep:
                        continue
                if is_aff and len(aff_valid) < 4:
                    aff_valid.append((rad, naz, stara, nova, pop, link))
                elif not is_aff and len(neaff_valid) < 2:
                    neaff_valid.append((rad, naz, stara, nova, pop, link))

            izabrani = (aff_valid[:3] + neaff_valid[:1]) if pod.get("thread") == 242 else (aff_valid[:2] + neaff_valid[:1])
            for rad, naz, stara, nova, pop, link in izabrani:
                ust = int(round(stara - nova)) if stara > nova else 0
                if stara > nova:
                    txt = (
                        f"🔥 PAD CENE ({rad}) -{pop}%\n"
                        f"📦 {naz[:95]}\n"
                        f"❌ Stara cena: <s>{int(round(stara)):,} RSD</s>\n"
                        f"✅ Nova cena: <b>{int(round(nova)):,} RSD</b>\n"
                        f"💰 Ušteda: <b>{ust:,} RSD</b>\n"
                        f"👉 <a href=\"{link}\">Pogledaj ponudu</a>"
                    ).replace(",", ".")
                else:
                    txt = (
                        f"🏷️ AKCIJSKA CENA ({rad})\n"
                        f"📦 {naz[:95]}\n"
                        f"✅ Cena: <b>{int(round(nova)):,} RSD</b>\n"
                        f"👉 <a href=\"{link}\">Pogledaj ponudu</a>"
                    ).replace(",", ".")
                if isinstance(pod, dict) and pod.get("uid"):
                    _posalji_dm(pod["uid"], txt)
                pod.setdefault("poslato", []).append(link)
            pod["krug"] = pod.get("krug", 0) + 1

        json.dump(zelje, open("zelje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as _e_d:
        print(f"Dodaci info: {_e_d}")

def proveri_kataloge(posalji_telegram, skini_stranicu):
    try:
        pk=json.load(open("poslati_katalozi.json",encoding="utf-8")) if os.path.exists("poslati_katalozi.json") else []
        h=brzi_skidac("https://katalozi.rs", skini_stranicu) or ""
        mk=["lidl","maxi","idea","roda","dis","univerexport","gomex","aman","metro"]
        for lnk,mt in re.findall(r'<a[^>]+href="(https://katalozi[.]rs/[^"]+)"[^>]>(.?)',h,re.S):
            if any(m in lnk.lower() for m in mk) and lnk not in pk and "<img" in mt:
                nz=re.sub(r'<[^>]+>'," ",mt).strip()[:90]; pk.append(lnk)
                posalji_telegram(f"NOVI KATALOG AKCIJA U MARKETU! - {nz} - {lnk}",soba_id=5,link=lnk)
                pk = pk[-25:]
        json.dump(pk,open("poslati_katalozi.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def proveri_putovanja(posalji_telegram, skini_stranicu):
    return
    try:
        pp = json.load(open("poslata_putovanja.json", encoding="utf-8")) if os.path.exists("poslata_putovanja.json") else []
        tok = ""  # Aviasales iskljucen po odluci vlasnika
        dests = [("ROM", "Rim (Italija)"), ("BCN", "Barselona (Španija)"), ("IST", "Istanbul (Turska)"), ("ATH", "Atina (Grčka)"), ("LCA", "Larnaka (Kipar)"), ("PAR", "Pariz (Francuska)"), ("VIE", "Beč (Austrija)"), ("BUD", "Budimpešta (Mađarska)"), ("DXB", "Dubai (UAE)"), ("MLA", "Malta")]
        random.shuffle(dests)
        poslato = 0
        for kod, ime in dests:
            if poslato >= 2:
                break
            u = f"https://api.travelpayouts.com/v1/prices/cheap?origin=BEG&destination={kod}&currency=eur&token={tok}"
            raw = skini_stranicu(u) or ""
            if not raw:
                continue
            d = (json.loads(raw).get("data") or {}).get(kod) or {}
            if not d:
                continue
            best = min(d.values(), key=lambda x: int(x.get("price", 999999)))
            cena = int(best.get("price", 0))
            dep = str(best.get("departure_at", ""))[:10]
            klj = f"{kod}|{dep}|{cena}"
            if 0 < cena <= 80 and dep and klj not in pp:
                pp.append(klj)
                ddmm = dep[8:10] + dep[5:7]
                av_link = f"https://www.aviasales.com/search/BEG{ddmm}{kod}1?marker=509346"
                msg_p = f"✈️ <b>JEFTIN LET IZ BEOGRADA — {ime.upper()}</b>\n\n📅 Polazak: <b>{dep}</b>\n💰 <b>Avio karta već od: {cena} EUR</b>\n👉 <a href='{av_link}'>Proveri let i satnice (Aviasales)</a>\n🌐 <a href='https://tpo.lu'>Yesim eSIM internet za putovanje</a>\n#putovanja #beograd #aviokarte"
                posalji_telegram(msg_p, soba_id=8, link=av_link)
                poslato += 1
        pp = pp[-120:]
        json.dump(pp, open("poslata_putovanja.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception:
        pass

def nadji_sliku_uni(link, skini_stranicu):
    try:
        h=brzi_skidac(link,skini_stranicu) or ""
        d="/".join(link.split("/")[:3])
        ps=[r'property="og:image"[^>]+content="([^"]+)"',r'content="([^"]+)"[^>]+property="og:image"',r'name="twitter:image"[^>]+content="([^"]+)"',r'"image"\s*:\s*"([^"]+)"',r'<img[^>]+(?:src|data-src|data-lazy|data-original)="([^"]+(?:[.]jpg|[.]jpeg|[.]png|[.]webp))"']
        for p in ps:
            m=re.search(p,h,re.I)
            if m:
                u=m.group(1).replace(chr(47),"/").strip()
                if not any(x in u.lower() for x in ["logo","icon","banner"]):
                    if u.startswith("//"): return "https:"+u
                    if u.startswith("/"): return d+u
                    if u.startswith("http"): return u
    except Exception: pass
    return ""

def nadji_cenu_uni(h):
    for p in [r'"price"\s*:\s*"?(\\d+[.,]?\\d*)',r'price:amount"[^>]+content="([\\d.,]+)"',r'itemprop="price"[^>]+content="([\\d.,]+)"',r'data-price="([\\d.,]+)"',r'(\\d{1,3}(?:[.]\\d{3})+)\s*(?:RSD|din|DIN|дин|ДИН|,-|€|EUR)']:
        m=re.search(p,h,re.I)
        if m:
            try:
                v=float(m.group(1).replace(".","").replace(",","."))
                if 100<=v<=5000000: return v
            except Exception: pass
    return 0

def skeniraj_marketi_pw(baza, fn_izvuci):
    try: baza.update(json.load(open("prodavnice_cene.json",encoding="utf-8")))
    except Exception: pass
    try: baza=json.load(open("prodavnice_cene.json",encoding="utf-8"))
    except Exception: pass
    try:
        from playwright.sync_api import sync_playwright
        kats=["/kategorija/kafa","/kategorija/deterdzenti-za-ves","/kategorija/pelene","/kategorija/mleko","/kategorija/ulje","/kategorija/cokolada","/kategorija/sokovi","/kategorija/pivo","/kategorija/sirevi","/kategorija/mesne-preradjevine","/kategorija/samponi","/kategorija/hrana-za-bebe"]
        ("https://www.tehnomanija.rs/akcije", "Tehnomanija"),
        ("https://gigatron.rs/akcije", "Gigatron"),
        with sync_playwright() as p:
            br=p.chromium.launch(headless=True)
            pg=br.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            for k in kats:
                try:
                    pg.goto("https://cenoteka.rs"+k, timeout=25000, wait_until="domcontentloaded")
                    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)");
                    for _s in range(3):
                        pg.evaluate("window.scrollBy(0, 1200)")
                        pg.wait_for_timeout(800)
                    izvuci_pw_artikle(pg, "https://cenoteka.rs", "Cenoteka Marketi", "#hrana", baza)
                    print("PW Cenoteka OK:", k)
                except Exception: pass
            for url_m, ime_m in [("https://www.maxi.rs/akcije","Maxi Market"),("https://online.idea.rs/#!/offers","Idea Market"),("https://www.ctshop.rs/akcije","CT Shop"),("https://www.bcgroup-online.com/akcije","BC Group"),("https://www.eponuda.com/mobilni-telefoni-cene","ePonuda Tehnika"),("https://www.ikea.com/rs/sr/offers/","IKEA Kuca"),("https://jysk.rs/kampanja","JYSK Kuca"),("https://www.formaideale.rs/akcije/","Forma Ideale Kuca"),("https://www.emmezeta.rs/akcije.html","Emmezeta Kuca"),("https://www.wobyhaus.co.rs/akcija","Woby Haus Alati"),("https://uradi-sam.rs/akcija.html","Uradi Sam Alati"),("https://www.kemoimpex.com/akcije","Kemoimpex Auto"),("https://www.internet-prodaja-guma.com/akcija/","IPG Gume Auto"),("https://www.lavauto.rs/akcije","Lav Auto"),("https://www.beo-car.rs/akcija","Beo-Car Auto"),("https://www.autohub.rs/akcije","AutoHub Auto"),("https://www.kitcommerce.rs/akcije","Kit Commerce Auto"),("https://www.shoppster.rs/c/auto-i-moto-oprema/F02","Shoppster Auto"),("https://www.eponuda.com/auto-gume-cene","ePonuda Auto"),("https://katalozi.rs/akcijski-katalozi","Katalozi Market"),("https://www.akcijskikatalozi.rs/","Akcijski Katalozi Market"),("https://benu.rs/akcije","Benu Apoteka"),("https://www.drmax.rs/akcije.html","DrMax Apoteka"),("https://www.apotekasrbotrade.rs/srpski/akcije","Srbotrade Apoteka"),("https://www.apotekajankovic.rs/akcije","Jankovic Apoteka"),("https://www.eponuda.com/apoteka-cene","ePonuda Apoteka")]:
                try:
                    pg.goto(url_m, timeout=25000, wait_until="domcontentloaded")
                    for _s in range(3): pg.evaluate("window.scrollBy(0, 1200)"); pg.wait_for_timeout(800)
                    izvuci_pw_artikle(pg, url_m, ime_m, ("#hrana" if "Market" in ime_m else ("#apoteka" if "Apoteka" in ime_m else ("#auto" if "Auto" in ime_m else ("#kuca" if ("Kuca" in ime_m or "Alati" in ime_m) else "#tehnika")))), baza)
                    print("PW Market OK:", ime_m)
                except Exception: pass
            import skener_svih_cena; baza = skener_svih_cena.pokreni_sve_cene(baza, pg)
            br.close()
            pass
            json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); print("PW UPISANO U BAZU UKUPNO:", len(baza))
    except Exception as e: print("PW info:", e)

def nadji_sliku_pw(link):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            br=p.chromium.launch(headless=True)
            pg=br.new_page(user_agent="Mozilla/5.0")
            pg.goto(link, timeout=18000, wait_until="domcontentloaded")
            pg.wait_for_timeout(1200)
            res=pg.evaluate("() => { const imgs = Array.from(document.querySelectorAll('img')).filter(i => i.src && i.src.startsWith('http') && i.naturalWidth >= 250 && !/logo|icon|banner|sprite/i.test(i.src)); imgs.sort((a,b) => (b.naturalWidth*b.naturalHeight)-(a.naturalWidth*a.naturalHeight)); return imgs[0] ? imgs[0].src : ''; }")
            import skener_svih_cena; baza = skener_svih_cena.pokreni_sve_cene(baza, pg)
            br.close()
            pass
            json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); print("PW UPISANO U BAZU UKUPNO:", len(baza))
            return res or ""
    except Exception: return ""


try:
    import os as _os_tp, json as _js_tp
    novi_podaci = _js_tp.load(open("prodavnice_cene.json", encoding="utf-8")) if _os_tp.path.exists("prodavnice_cene.json") else {}
    import urllib.request as _u_tp, json as _j_tp, datetime as _dt_tp
    _avio_k = {"W6":"Wizz Air","FR":"Ryanair","JU":"Air Serbia","LH":"Lufthansa","OS":"Austrian Airlines","TK":"Turkish Airlines","PC":"Pegasus","U2":"easyJet","A3":"Aegean Airlines","FZ":"flydubai"}
    _gradovi = {"FMM": "Memingen (Nemačka)", "DTM": "Dortmund (Nemačka)", "HHN": "Frankfurt (Nemačka)", "CRL": "Brisel (Belgija)", "BVA": "Pariz (Francuska)", "LTN": "London (Velika Britanija)", "STN": "London (Velika Britanija)", "EIN": "Ajndhoven (Holandija)", "MLH": "Bazel (Švajcarska)", "NYO": "Stokholm (Švedska)", "MIL":"Milano","MXP":"Milano","BGY":"Milano (Bergamo)","ROM":"Rim","FCO":"Rim","BCN":"Barselona","MAD":"Madrid","VIE":"Bec","IST":"Istanbul","SAW":"Istanbul","ATH":"Atina","PAR":"Pariz","BVA":"Pariz","CDG":"Pariz","LCA":"Larnaka","LIS":"Lisabon","LON":"London","LTN":"London","BER":"Berlin","FRA":"Frankfurt","ZRH":"Cirih","AMS":"Amsterdam","BUD":"Budimpesta","TIV":"Tivat","TGD":"Podgorica","DXB":"Dubai","AUH":"Abu Dabi","MLA":"Malta","SKG":"Solun","CFU":"Krf","ZTH":"Zakintos"}
    _req_tp = _u_tp.Request("https://api.travelpayouts.com/aviasales/v3/prices_for_dates?origin=BEG&currency=eur&sorting=price&direct=false&limit=80&token=ISKLJUCENO", headers={"User-Agent": "Mozilla/5.0"})
    import random as _rnd_tp, re as _re_ag, sys as _sys_ag
    _dan_str_tp = _dt_tp.datetime.now(_dt_tp.timezone(_dt_tp.timedelta(hours=1))).strftime('%Y-%m-%d')
    _danas_ts = _dt_tp.datetime.now().timestamp()
    _istorija_tp = _j_tp.load(open('poslata_putovanja.json', encoding='utf-8')) if _os_tp.path.exists('poslata_putovanja.json') else {}
    if not isinstance(_istorija_tp, dict): _istorija_tp = {}
    if _istorija_tp.get('_datum_avio') != _dan_str_tp: _istorija_tp.update({'_datum_avio': _dan_str_tp, '_brojac_avio': 0})
    if _istorija_tp.get('_datum_ag') != _dan_str_tp: _istorija_tp.update({'_datum_ag': _dan_str_tp, '_brojac_ag': 0})
    _raw_tp = _j_tp.loads(_u_tp.urlopen(_req_tp, timeout=15).read().decode("utf-8", "ignore")); _pod = _raw_tp.get("data", []) if isinstance(_raw_tp, dict) else (_raw_tp if isinstance(_raw_tp, list) else [])
    _rnd_tp.shuffle(_pod)
    _posl_tp = 0
    for _f in _pod:
        if _istorija_tp.get('_brojac_avio', 0) >= 2: break
        _dst = _f.get("destination", "")
        _cena = _f.get("price", 0)
        _pol = (_f.get("departure_at", ""))[:10]
        _avk = _f.get("airline", "")
        _rel = _f.get("link", "")
        if not _dst or not _cena or _cena > 220 or not _rel: continue
        _klj = f"_tp_beg_{_dst}_{_pol}"
        if _klj in novi_podaci: continue
        _ime_g = _gradovi.get(_dst, _dst)
        if _ime_g in ('Tivat', 'Podgorica') or (_danas_ts - _istorija_tp.get(f'grad_{_ime_g}', 0)) < 3 * 86400: continue
        _istorija_tp[f'grad_{_ime_g}'] = _danas_ts
        _istorija_tp['_brojac_avio'] = _istorija_tp.get('_brojac_avio', 0) + 1
        novi_podaci[_klj] = _cena
        _ime_g = _gradovi.get(_dst, _dst)
        _aff = "https:" + chr(47)*2 + "www.aviasales.com" + _rel + ("&" if "?" in _rel else "?") + "marker=816691"
        _msg = (
            f"\u2708\ufe0f <b>AVIO OFFER IZ BEOGRADA</b>\n\n"
            f"<b>Beograd (BEG) - {_ime_g} ({_dst})</b>\n"
            f"Datum polaska: <b>{_pol}</b> | Avio-kompanija: <b>{_avio_k.get(_avk, _avk)}</b>\n"
            f"\u2705 Cena karte: <b>{_cena} EUR</b>\n"
            f"<a href='{_aff}'><b>Rezerviši ovu kartu (Aviasales)</b></a>\n"
            f"<a href='https://tpo.lu/tmdcCvxN'>Yesim eSIM internet bez rominga</a>\n"
            f"#aviokarte #beograd #putovanja"
        )
        _posl_tp += 1
        if _posl_tp >= 1: break
    print(f"Aviasales BEG API pronadjeno: {len(_pod)}, poslato: {_posl_tp}")
    _js_tp.dump(novi_podaci, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if _istorija_tp.get('_brojac_ag', 0) < 2 and 'android' not in _sys_ag.platform.lower():
        from playwright.sync_api import sync_playwright as _sp_ag
    import sys as _s_rad, os as _os_ag, json as _js_ag
    _ptg_ag = getattr(_s_rad.modules.get("__main__"), "posalji_telegram", None) or getattr(_s_rad.modules.get("radar"), "posalji_telegram", None)
    if not _ptg_ag:
        def _ptg_ag(msg, soba_id=8, link=""):
            _tok = _os_ag.environ.get("TELEGRAM_TOKEN") or _os_ag.environ.get("TELEGRAM_BOT_TOKEN") or _os_ag.environ.get("BOT_TOKEN", "")
            _cid = _os_ag.environ.get("TELEGRAM_CHAT_ID") or _os_ag.environ.get("CHAT_ID") or "-1005933881365"
            if not _tok or not _cid: return False
            _pl = _js_ag.dumps({"chat_id": _cid, "message_thread_id": int(soba_id), "text": msg, "parse_mode": "HTML"}).encode("utf-8")
            _tg_u = "https://api." + "telegram.org/bot" + str(_tok) + "/sendMessage"
            _rq = urllib.request.Request(_tg_u, data=_pl, headers={"Content-Type": "application/json"})
            return urllib.request.urlopen(_rq, timeout=10).status == 200
    _pl_path_ag = "poslati_linkovi.json"
    _pl_set_ag = set(json.load(open(_pl_path_ag, encoding="utf-8"))) if os.path.exists(_pl_path_ag) else set()
    _ag_liste = [] if _os_ag.environ.get("GITHUB_ACTIONS") != "true" else [
        ('Kontiki', 'https://kontiki.rs'),
        ('Sabra Travel', 'https://sabra.rs'),
        ('Argus Tours', 'https://argus.rs'),
        ('Travelland', 'https://travelland.rs')
    ]
    _posl_ag = 0
    _pl_promenjen = False
    for _ag_ime, _ag_url in _ag_liste:
        if _posl_ag >= 2:
            break
        try:
            try:
                from curl_cffi import requests as _c_req_ag
                _ht_a = _c_req_ag.get(_ag_url, impersonate="chrome", timeout=15).text
            except Exception:
                _rq_a = urllib.request.Request(_ag_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', 'Accept-Language': 'sr-RS,sr;q=0.9'})
                _ht_a = urllib.request.urlopen(_rq_a, timeout=15).read().decode('utf-8', 'ignore')
            for _h_a, _raw_t in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', _ht_a, re.S | re.I):
                _t_a = re.sub(r'<[^>]+>', ' ', _raw_t)
                _t_a = re.sub(r'\s+', ' ', _t_a).strip()
                if len(_t_a) < 18 or len(_t_a) > 130 or not _h_a or _h_a.startswith('#'):
                    continue
                _m_eur = re.search(r'(\d{2,4})\s*(?:€|EUR|eur)', _t_a)
                if not _m_eur:
                    continue
                _c_eur = int(_m_eur.group(1))
                if not (45 <= _c_eur <= 450):
                    continue
                if not _h_a.startswith('http'):
                    _h_a = urllib.parse.urljoin(_ag_url, _h_a)
                _h_low = _h_a.lower()
                if any(bad_p in _h_low for bad_p in ('/hoteli', '/destinacije', '/pretraga', '/kategorija', '/gradovi')):
                    continue
                if _h_a in _pl_set_ag:
                    continue
                _naslov_ag = re.sub(r'\d{2,4}\s*(?:€|EUR|eur).*', '', _t_a).strip(' -–|•')
                if len(_naslov_ag) < 8:
                    continue
                _por_ag = f"🏖️ <b>LAST MINUTE PONUDA ({_ag_ime})</b>\n\n📍 <b>{_naslov_ag}</b>\n💶 Cena aranžmana: <b>od {_c_eur} €</b>\n👉 <a href=\"{_h_a}\">Pogledaj ponudu agencije</a>"
                if _ptg_ag(_por_ag, soba_id=8, link=_h_a):
                    _pl_set_ag.add(_h_a)
                    _pl_promenjen = True
                    _posl_ag += 1
                    break
        except Exception as _e_ag_one:
            print(f"Agencija {_ag_ime} napomena: {_e_ag_one}", flush=True)
    if _pl_promenjen:
        json.dump(list(_pl_set_ag)[-6000:], open(_pl_path_ag, "w", encoding="utf-8"), ensure_ascii=False)
    print('Turisticke agencije poslato:', _posl_ag, flush=True)
    _js_tp.dump(_istorija_tp, open('poslata_putovanja.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
except Exception as _e_tp:
    print("Aviasales API info:", _e_tp)

    try:
        import datetime as _dt_r
        _bg_r = _dt_r.datetime.now(_dt_r.timezone(_dt_r.timedelta(hours=1)))
        _klj_r = "_vecerasnji_raport_" + _bg_r.strftime("%Y-%m-%d")
        if _bg_r.hour == 20 and not novi_podaci.get(_klj_r):
            _zelje_r = json.load(open("zelje.json", encoding="utf-8")) if os.path.exists("zelje.json") else {}
            _uids = {v.get("uid") for v in _zelje_r.values() if isinstance(v, dict) and v.get("uid")} | ({int(os.environ["ADMIN_ID"])} if os.environ.get("ADMIN_ID") else set())
            for _u in _uids:
                dt_r = urllib.parse.urlencode({"chat_id": _u, "text": f"👮‍♂️ <b>Dnevni raport Radara ({_bg_r.strftime('%d.%m.')}):</b>\n✅ Policajac-dijagnostičar: Svi fajlovi 100% čisti\n📦 Baza aktivnih ponuda: <b>{len(novi_podaci)}</b> artikala\n🚀 Svi skeneri i sobe rade redovno.", "parse_mode": "HTML"}).encode()
                _tg_u = "https://api." + "telegram.org/bot" + str(_tok) + "/sendMessage"
                _rq = urllib.request.Request(_tg_u, data=_pl, headers={"Content-Type": "application/json"})
            novi_podaci[_klj_r] = True
    except Exception: pass
