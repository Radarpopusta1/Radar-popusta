import sys
if "android" in sys.platform.lower():
    print("Grupa3 info: Android preskace Playwright", flush=True)
    sys.exit(0)
import asyncio, datetime, json, os, re, time, urllib.request
from playwright.async_api import async_playwright

PRODAVNICE_G3 = [
    ("Macola (Apple)", "https://macola.rs", 4),
    ("Game Centar", "https://gamecentar.rs", 4),
    ("Konovo", "https://konovo.rs", 4),
    ("Gigatron", "https://gigatron.rs", 4),
    ("Planet Bike", "https://planetbike.rs", 2),
    ("Markoni Sport", "https://markonisport.rs", 2),
    ("Ring Sport", "https://ringsport.rs", 2),
    ("Okov", "https://okov.rs", 1188),
    ("Keramika Jovanović", "https://keramikajovanovic.rs", 250),
    ("Oaza Zdravlja", "https://oazazdravlja.rs", 7),
    ("KiddyJoy", "https://kiddyjoy.rs", 3),
    ("Bio Špajz", "https://biospajz.rs", 7),
    ("Watch.rs", "https://watch.rs", 9),
    ("Pet Centar", "https://pet-centar.rs", 3),
    ("Aksa", "https://aksa.rs", 3),
    ("Lavirint", "https://lavirint.rs", 3),
    ("Legend", "https://legend.rs", 9),
    ("Movem", "https://movem.rs", 9),
    ("Bomar", "https://bomar.rs", 9),
    ("Bosch Home", "https://bosch-home.rs", 6),
    ("Simpo", "https://simpo.rs", 250),
    ("Totalbike", "https://totalbike.rs", 2),
]

TOP_BRENDOVI_SATOVA = (
    "casio", "g-shock", "fossil", "festina", "citizen", "seiko", "tissot",
    "tommy hilfiger", "boss", "armani", "guess", "diesel", "jacques lemans",
    "michael kors", "swatch", "timex", "police", "nautica", "jaguar", "candino"
)

SKI_RECI = ("skij", "ski ", "pancer", "snowboard", "snoubord", "sanke", "sanki", "kaciga za skij", "ski naoč", "ski naoc", "ski jakn", "ski pantalon", "štapovi za skij", "stapovi za skij", "скиј", "панцериц", "санке")
BICIKL_RECI = ("bicikl", "бицикл", "mtb", "e-bike", "ebike", "capriolo", "polar ", "scott ", "cube ", "merida ", "bianchi", "ktm bicikl", "dečiji bicikl", "deciji bicikl", "gradski bicikl", "drumski bicikl", "planinski bicikl")
PLAFONI = {2: 45000, 3: 14500, 9: 28000, 274: 11000, 271: 18000, 4: 45000, 7: 18000, 250: 45000, 1188: 55000, 6: 85000, 5: 60000, 8: 69000}

def ocisti_cenu(txt):
    m = re.findall(r"(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{4,6}(?:,\d{2})?)\s*(?:rsd|din)", txt, re.I)
    vals = []
    for x in m:
        v = float(x.replace(".", "").replace(",", "."))
        if 400 <= v <= 250000:
            vals.append(v)
    return sorted(set(vals))

def proveri_zelje_g3(pronadjeni_artikli):
    if not os.path.exists("zelje.json") or not pronadjeni_artikli:
        return
    tok = os.environ.get("TELEGRAM_TOKEN", "")
    if not tok:
        return
    try:
        zelje = json.load(open("zelje.json", encoding="utf-8"))
    except Exception:
        return
    promenjeno = False
    for klj_z, pod in list(zelje.items()):
        if not isinstance(pod, dict):
            continue
        uid = pod.get("uid")
        reci_tr = [w.lower() for w in str(pod.get("tr", "")).split() if len(w) >= 2]
        if not uid or not reci_tr:
            continue
        poslato_z = set(pod.get("poslato", []))
        for art in pronadjeni_artikli:
            link = art["link"]
            if link in poslato_z:
                continue
            if all(w in (art["radnja"] + " " + art["naziv"]).lower() for w in reci_tr):
                msg = f"<b>PRONADJENO ZA VAS!</b>\n{art['radnja']} - <b>{art['naziv']}</b>\nCena: <b>{int(art['cena']):,} RSD</b>\n{link}".replace(",", ".")
                try:
                    data = json.dumps({"chat_id": uid, "text": msg, "parse_mode": "HTML"}).encode("utf-8")
                    req = urllib.request.Request(f"https://telegram.org{tok}/sendMessage", data=data, headers={"Content-Type": "application/json"})
                    urllib.request.urlopen(req, timeout=10)
                    pod.setdefault("poslato", []).append(link)
                    promenjeno = True
                    break
                except Exception:
                    pass
    if promenjeno:
        try:
            json.dump(zelje, open("zelje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        except Exception:
            pass

async def skeniraj_radnju(_rad, sem, ctx, naziv_radnje, url, soba, poslato_set, sat_vec_poslat, sezonski_mod, ski_vec_poslat, bicikl_vec_poslat):
    rezultati, svi_za_zelje = [], []
    je_sat = (naziv_radnje == "Watch.rs")
    if je_sat and sat_vec_poslat:
        return rezultati, svi_za_zelje
    async with sem:
        page = await ctx.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await page.wait_for_timeout(3500)
            limit_kartica = 100 if je_sat else (80 if soba == 2 else 45)
            kartice = await page.evaluate(f"""() => {{
                const els = document.querySelectorAll('article, .product, .product-item, .product-card, .item, [class*="product"]');
                const out = [];
                for (const el of els) {{
                    const txt = (el.innerText || '').trim();
                    if (!/rsd|din/i.test(txt) || txt.length < 15 || txt.length > 500) continue;
                    const a = el.querySelector('a[href]');
                    const img = el.querySelector('img');
                    const h = el.querySelector('h1, h2, h3, h4, .title, .name, [class*="name"], [class*="title"]');
                    out.push({{
                        naslov: (h ? h.innerText : (a ? a.innerText : '')).trim(),
                        tekst: txt,
                        link: a ? a.href : '',
                        slika: img ? (img.src || img.getAttribute('data-src') || '') : ''
                    }});
                }}
                return out.slice(0, {limit_kartica});
            }}""")
            kandidati_sat, kandidati_ski, kandidati_bicikl = [], [], []
            for k in kartice:
                naslov = re.sub(r"\s+", " ", k["naslov"]).strip()
                if len(naslov) < 6 or naslov.lower().startswith("besplatna dostava") or not k["link"].startswith("http"):
                    continue
                cene = ocisti_cenu(k["tekst"])
                if not cene:
                    continue
                nova = cene[0]
                svi_za_zelje.append({"radnja": naziv_radnje, "naziv": naslov[:110], "cena": nova, "link": k["link"]})
                if len(cene) < 2:
                    continue
                stara = cene[-1]
                if stara <= nova or nova > PLAFONI.get(soba, 45000):
                    continue
                popust = round((1 - nova / stara) * 100)
                if popust < (25 if je_sat else 20) or popust > 80:
                    continue
                kljuc = f"g3|{naziv_radnje}|{naslov[:45].lower()}|{int(nova)}"
                if kljuc in poslato_set:
                    continue
                nl = naslov.lower()
                je_ski = (soba == 2) and (any(w in nl for w in SKI_RECI) or naziv_radnje == "Markoni Sport")
                je_bicikl = (soba == 2) and any(w in nl for w in BICIKL_RECI)
                if je_sat and not any(b in nl for b in TOP_BRENDOVI_SATOVA):
                    continue
                if sezonski_mod and je_ski and ski_vec_poslat:
                    continue
                if sezonski_mod and je_bicikl and bicikl_vec_poslat:
                    continue
                ok_ep, znacka = _rad.proveri_eponuda_cenu(naslov, nova)
                if not ok_ep:
                    continue
                usteda = stara - nova
                if je_sat:
                    naslov_tag = f"{znacka}⌚ <b>SAT DANA (-{popust}%) | {naziv_radnje}</b>\n"
                elif sezonski_mod and je_ski:
                    naslov_tag = f"{znacka}🎿 <b>SKI PONUDA DANA (-{popust}%) | {naziv_radnje}</b>\n"
                elif sezonski_mod and je_bicikl:
                    naslov_tag = f"{znacka}🚲 <b>BICIKL NEDELJE (-{popust}%) | {naziv_radnje}</b>\n"
                else:
                    naslov_tag = f"{znacka}🔥 <b>-{popust}% | {naziv_radnje}</b>\n"
                msg = naslov_tag + f"📦 {naslov[:110]}\n💰 Nova cena: <b>{nova:,.0f} RSD</b> (bila {stara:,.0f} RSD)\n💵 Ušteda: <b>{usteda:,.0f} RSD</b>\n".replace(",", ".")
                if je_sat:
                    kandidati_sat.append((popust, usteda, kljuc, soba, msg, k["link"], k["slika"], "sat"))
                elif sezonski_mod and je_ski:
                    kandidati_ski.append((popust, usteda, kljuc, soba, msg, k["link"], k["slika"], "ski"))
                elif sezonski_mod and je_bicikl:
                    kandidati_bicikl.append((popust, usteda, kljuc, soba, msg, k["link"], k["slika"], "bicikl"))
                else:
                    rezultati.append((kljuc, soba, msg, k["link"], k["slika"], "normal"))
                    if len(rezultati) >= 2:
                        break
            for lista_k in (kandidati_sat, kandidati_ski, kandidati_bicikl):
                if lista_k:
                    lista_k.sort(key=lambda x: (x[0], x[1]), reverse=True)
                    _, _, kljuc, soba, msg, link, slika, tip = lista_k[0]
                    rezultati.append((kljuc, soba, msg, link, slika, tip))
        except Exception as e:
            print(f"[G3] {naziv_radnje} info: {str(e)[:60]}", flush=True)
        finally:
            await page.close()
    return rezultati, svi_za_zelje

async def main():
    import radar as _rad
    sad = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    danas = sad.strftime("%Y-%m-%d")
    nedelja_kljuc = f"{sad.isocalendar()[0]}-W{sad.isocalendar()[1]:02d}"
    sezonski_mod = (danas < "2027-03-01")
    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    poslato = set(baza.get("_grupa3_poslato", []))
    sat_vec_poslat = (baza.get("_sat_poslato_datum") == danas)
    ski_vec_poslat = (baza.get("_ski_poslato_datum") == danas)
    bicikl_vec_poslat = (baza.get("_bicikl_poslato_nedelja") == nedelja_kljuc)
    sem = asyncio.Semaphore(4)
    prioritetni, ostali, svi_artikli_zelje = [], [], []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36", locale="sr-RS")
        odgovori = await asyncio.gather(*[skeniraj_radnju(_rad, sem, ctx, r, u, s, poslato, sat_vec_poslat, sezonski_mod, ski_vec_poslat, bicikl_vec_poslat) for r, u, s in PRODAVNICE_G3])
        for r_lista, z_lista in odgovori:
            svi_artikli_zelje.extend(z_lista)
            for item in r_lista:
                (prioritetni if item[5] in ("sat", "ski", "bicikl") else ostali).append(item)
        await browser.close()
    proveri_zelje_g3(svi_artikli_zelje)
    za_slanje, uzeti = [], set()
    for item in prioritetni:
        if item[5] not in uzeti:
            za_slanje.append(item); uzeti.add(item[5])
    za_slanje.extend(ostali[:max(0, 12 - len(za_slanje))])
    poslato_broj = 0
    for kljuc, soba, msg, link, slika, tip in za_slanje:
        try:
            _rad.posalji_telegram(msg, soba_id=soba, link=link, slika=slika or None)
            poslato.add(kljuc); poslato_broj += 1
            if tip == "sat": sat_vec_poslat = True
            elif tip == "ski": ski_vec_poslat = True
            elif tip == "bicikl": bicikl_vec_poslat = True
            time.sleep(1.2)
        except Exception as e:
            print("[G3] Slanje info:", e, flush=True)
    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    baza["_grupa3_poslato"] = list(poslato)[-4000:]
    if sat_vec_poslat: baza["_sat_poslato_datum"] = danas
    if ski_vec_poslat: baza["_ski_poslato_datum"] = danas
    if bicikl_vec_poslat: baza["_bicikl_poslato_nedelja"] = nedelja_kljuc
    json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"[G3] Zavrseno! Pregledano za zelje: {len(svi_artikli_zelje)}, poslato: {poslato_broj}.", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
