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
                const txt = (box.innerText || "").replace(/\s+/g, " ").trim();
                if (txt.length < 10 || txt.length > 1500) return;
                const pEl = box.querySelector("[itemprop=price], [data-price], [class*=price], [class*=cena]");
                const pTxt = pEl ? (pEl.getAttribute("content") || pEl.getAttribute("data-price") || pEl.innerText || "") : "";
                const m = (pTxt + " " + txt).match(/(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{2})?|\d{4,6}(?:[.,]\d{2})?)/);
                if (!m) return;
                seen.add(a.href);
                const hEl = box.querySelector("h1, h2, h3, h4, [class*=title], [class*=name]");
                const naslov = (hEl ? hEl.innerText : txt).replace(/\s+/g, " ").trim();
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
            naz = re.sub(r"\d[\d.,\s]*(?:RSD|din|DIN|дин|ДИН|,-).*", "", st.get("naslov", "")).strip()[:110]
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
    try: novi_podaci=json.load(open("prodavnice_cene.json",encoding="utf-8"))
    except Exception: novi_podaci={}
    try:
        zelje=json.load(open("zelje.json",encoding="utf-8")) if os.path.exists("zelje.json") else {}
        res=json.loads(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/getUpdates?timeout=1&offset=-1",timeout=10).read().decode("utf-8"))
        lista_u = res.get("result", [])
        if lista_u:
            try: urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={lista_u[-1]['update_id']+1}&timeout=1", timeout=5)
            except Exception: pass
        for u in lista_u:
            msg=u.get("message") or u.get("channel_post") or {}
            tekst=str(msg.get("text","")).strip()
            if tekst.lower().startswith("/prati "):
                tr=tekst[7:].strip().lower(); kor=msg.get("from",{}); naziv=kor.get("username") or kor.get("first_name","Kupac")
                zelje[tr]={"user":naziv,"thread":msg.get("message_thread_id"),"poslato":[]}
                posalji_telegram(f"DODATO U RADAR: Pratimo za vas {tr} u svim prodavnicama!",soba_id=msg.get("message_thread_id"))
        for tr,pod in list(zelje.items()):
            for link,info in novi_podaci.items():
                if tr in info.get("naziv","").lower() and link not in pod.get("poslato",[]):
                    ut="@"+pod["user"] if not pod["user"].startswith("@") else pod["user"]
                    r=info.get("radnja",""); n=info.get("naziv",""); c=int(info.get("cena",0))
                    posalji_telegram(f"PRONADJENO ZA {ut}! - {r} - {n} - Cena: {c:,} RSD - {link}",soba_id=pod.get("thread"),link=link)
                    pod.setdefault("poslato",[]).append(link)
        json.dump(zelje,open("zelje.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def proveri_kataloge(posalji_telegram, skini_stranicu):
    try:
        pk=json.load(open("poslati_katalozi.json",encoding="utf-8")) if os.path.exists("poslati_katalozi.json") else []
        h=brzi_skidac("katalozi.rs") or ""
        mk=["lidl","maxi","idea","roda","dis","univerexport","gomex","aman","metro"]
        for lnk,mt in re.findall(r'<a[^>]+href="(https://katalozi[.]rs/[^"]+)"[^>]>(.?)',h,re.S):
            if any(m in lnk.lower() for m in mk) and lnk not in pk and "<img" in mt:
                nz=re.sub(r'<[^>]+>'," ",mt).strip()[:90]; pk.append(lnk)
                posalji_telegram(f"NOVI KATALOG AKCIJA U MARKETU! - {nz} - {lnk}",soba_id=5,link=lnk)
                if len(pk)>25: break
        json.dump(pk,open("poslati_katalozi.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def proveri_putovanja(posalji_telegram, skini_stranicu):
    try:
        pp=json.load(open("poslata_putovanja.json",encoding="utf-8")) if os.path.exists("poslata_putovanja.json") else []
        for a in ['travelland.rs', 'argus.rs', 'filiptravel.rs', 'kontiki.rs', 'odeonworldtravel.rs', 'bigblue.rs', 'ponte.rs', 'sabra.rs', 'vivatravel.rs', 'fibula.rs', 'barcinotours.rs', 'planatours.rs', 'euroturs.rs', 'supernovatravel.rs', 'olympic.rs']:
            h=brzi_skidac("https://www."+a+"/last-minute",skini_stranicu) or ""
            for hr,tx in re.findall(r'<a[^>]+href="([^"]+)"[^>]>(.?)',h,re.S):
                cs=re.sub(r'<[^>]+>'," ",tx).strip()
                m=re.search(r'(\d{2,3})\s*(EUR|eur|€)',cs)
                if m and len(cs)>15:
                    pl=hr if hr.startswith("http") else "https://www."+a+("/" if not hr.startswith("/") else "")+hr
                    if pl not in pp:
                        pp.append(pl); posalji_telegram(f"LAST MINUTE PUTOVANJE ({a}) - {cs[:110]} - Cena od: {m.group(1)} EUR - {pl}",soba_id=8,link=pl)
                        if len(pp)>15: break
        json.dump(pp,open("poslata_putovanja.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def nadji_sliku_uni(link, skini_stranicu):
    try:
        h=brzi_skidac(link,skini_stranicu) or ""
        d="/".join(link.split("/")[:3])
        ps=[r'property="og:image"[^>]+content="([^"]+)"',r'content="([^"]+)"[^>]+property="og:image"',r'name="twitter:image"[^>]+content="([^"]+)"',r'"image"\s*:\s*"([^"]+)"',r'<img[^>]+(?:src|data-src|data-lazy|data-original)="([^"]+(?:[.]jpg|[.]jpeg|[.]png|[.]webp))"']
        for p in ps:
            m=re.search(p,h,re.I)
            if m:
                u=m.group(1).replace("\/","/").strip()
                if not any(x in u.lower() for x in ["logo","icon","banner"]):
                    if u.startswith("//"): return "https:"+u
                    if u.startswith("/"): return d+u
                    if u.startswith("http"): return u
    except Exception: pass
    return ""

def nadji_cenu_uni(h):
    for p in [r'"price"\s*:\s*"?(\d+[.,]?\d*)',r'price:amount"[^>]+content="([\d.,]+)"',r'itemprop="price"[^>]+content="([\d.,]+)"',r'data-price="([\d.,]+)"',r'(\d{1,3}(?:[.]\d{3})+)\s*(?:RSD|din|DIN|дин|ДИН|,-|€|EUR)']:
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
            for url_m, ime_m in [("https://www.maxi.rs/akcije","Maxi Market"),("https://online.idea.rs/#!/offers","Idea Market"),("https://www.ctshop.rs/akcije","CT Shop"),("https://ananas.rs/kategorije/mobilni-telefoni","Ananas Tehnika"),("https://www.bcgroup-online.com/akcije","BC Group"),("https://www.eponuda.com/mobilni-telefoni-cene","ePonuda Tehnika"),("https://www.ikea.com/rs/sr/offers/","IKEA Kuca"),("https://jysk.rs/kampanja","JYSK Kuca"),("https://www.formaideale.rs/akcije/","Forma Ideale Kuca"),("https://www.emmezeta.rs/akcije.html","Emmezeta Kuca"),("https://www.wobyhaus.co.rs/akcija","Woby Haus Alati"),("https://uradi-sam.rs/akcija.html","Uradi Sam Alati"),("https://www.kemoimpex.com/akcije","Kemoimpex Auto"),("https://www.internet-prodaja-guma.com/akcija/","IPG Gume Auto"),("https://www.lavauto.rs/akcije","Lav Auto"),("https://www.beo-car.rs/akcija","Beo-Car Auto"),("https://www.autohub.rs/akcije","AutoHub Auto"),("https://www.kitcommerce.rs/akcije","Kit Commerce Auto"),("https://www.shoppster.rs/c/auto-i-moto-oprema/F02","Shoppster Auto"),("https://www.eponuda.com/auto-gume-cene","ePonuda Auto"),("https://katalozi.rs/akcijski-katalozi","Katalozi Market"),("https://www.akcijskikatalozi.rs/","Akcijski Katalozi Market"),("https://benu.rs/akcije","Benu Apoteka"),("https://www.drmax.rs/akcije.html","DrMax Apoteka"),("https://www.apotekasrbotrade.rs/srpski/akcije","Srbotrade Apoteka"),("https://www.apotekajankovic.rs/akcije","Jankovic Apoteka"),("https://shop.lilly.rs/apoteka/akcije","Lilly Apoteka"),("https://www.eponuda.com/apoteka-cene","ePonuda Apoteka")]:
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
    import urllib.request as _ur_av, re as _re_av, datetime as _dt_av
    _dan_av = _dt_av.datetime.now().strftime('%Y-%m-%d')
    _av_url = "https:" + chr(47)*2 + "www.avio.rs" + chr(47) + "jeftine-avio-karte" + chr(47)
    _req_av = _ur_av.Request(_av_url, headers={"User-Agent": "Mozilla/5.0"})
    _html_av = _ur_av.urlopen(_req_av, timeout=15).read().decode("utf-8", "ignore")
    _stavke_av = _re_av.findall(r"(Beograd[^<]{3,60}?)<[^>]+>[^0-9]{0,20}(\d{2,4})\s*(?:€|EUR|eur)", _html_av, _re_av.I)
    _posl_av = 0
    for _ruta, _cena_s in _stavke_av:
        _ruta_c = _re_av.sub(r"\s+", " ", _ruta).strip(" -–|:")
        _cena_av = int(_cena_s)
        if not _ruta_c.lower().startswith("beograd") or _cena_av < 15 or _cena_av > 450:
            continue
        _klj_av = f"_avio_beg_{_dan_av}_{_ruta_c.lower()[:28]}"
        if _klj_av in baza:
            continue
        baza[_klj_av] = _cena_av
        _msg_av = (
            f"✈️ <b>AVIO OFFER IZ BEOGRADA</b>\n\n"
            f"✈️ <b>{_ruta_c}</b>\n"
            f"✅ Cena od: <b>{_cena_av} EUR</b>\n"
            f"👉 <a href=\"" + av + "\">Rezerviši najjeftiniju kartu (Aviasales)</a>\n"
            f"📶 Internet bez rominga (Yesim eSIM): " + ye + "\n"
            f"#aviokarte #beograd #putovanja"
        )
        posalji_telegram(_msg_av, 8, av)
        _posl_av += 1
        if _posl_av >= 2:
            break
    print(f"Avio.rs (Beograd) skenirano ponuda: {len(_stavke_av)}, poslato: {_posl_av}")
except Exception as _e_av:
    print("Avio Beograd info:", _e_av)
