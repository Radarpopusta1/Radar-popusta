import asyncio, datetime, json, os, re, time
from playwright.async_api import async_playwright
import radar as _rad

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
]

TOP_BRENDOVI_SATOVA = (
    "casio", "g-shock", "fossil", "festina", "citizen", "seiko", "tissot",
    "tommy hilfiger", "boss", "armani", "guess", "diesel", "jacques lemans",
    "michael kors", "swatch", "timex", "police", "nautica", "jaguar", "candino"
)

PLAFONI = {2: 18000, 3: 14500, 9: 28000, 274: 11000, 271: 18000, 4: 45000, 7: 18000, 250: 45000, 1188: 55000, 6: 85000, 5: 60000, 8: 69000}

def ocisti_cenu(txt):
    m = re.findall(r"(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{4,6}(?:,\d{2})?)\s*(?:rsd|din)", txt, re.I)
    vals = []
    for x in m:
        v = float(x.replace(".", "").replace(",", "."))
        if 400 <= v <= 250000:
            vals.append(v)
    return sorted(set(vals))

async def skeniraj_radnju(sem, ctx, naziv_radnje, url, soba, poslato_set, sat_vec_poslat_danas):
    rezultati = []
    je_sat = (naziv_radnje == "Watch.rs")
    if je_sat and sat_vec_poslat_danas:
        return rezultati
    async with sem:
        page = await ctx.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await page.wait_for_timeout(3500)
            limit_kartica = 100 if je_sat else 45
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
            kandidati_sat = []
            for k in kartice:
                naslov = re.sub(r"\s+", " ", k["naslov"]).strip()
                if len(naslov) < 6 or naslov.lower().startswith("besplatna dostava"):
                    continue
                if je_sat and not any(b in naslov.lower() for b in TOP_BRENDOVI_SATOVA):
                    continue
                cene = ocisti_cenu(k["tekst"])
                if len(cene) < 2:
                    continue
                nova, stara = cene[0], cene[-1]
                if stara <= nova or nova > PLAFONI.get(soba, 45000):
                    continue
                popust = round((1 - nova / stara) * 100)
                if popust < (25 if je_sat else 20) or popust > 80:
                    continue
                kljuc = f"g3|{naziv_radnje}|{naslov[:45].lower()}|{int(nova)}"
                if kljuc in poslato_set or not k["link"].startswith("http"):
                    continue
                ok_ep, znacka = _rad.proveri_eponuda_cenu(naslov, nova)
                if not ok_ep:
                    continue
                usteda = stara - nova
                msg = (
                    f"{znacka}⌚ <b>SAT DANA (-{popust}%) | {naziv_radnje}</b>\n" if je_sat else
                    f"{znacka}🔥 <b>-{popust}% | {naziv_radnje}</b>\n"
                ) + (
                    f"📦 {naslov[:110]}\n"
                    f"💰 Nova cena: <b>{nova:,.0f} RSD</b> (bila {stara:,.0f} RSD)\n"
                    f"💵 Ušteda: <b>{usteda:,.0f} RSD</b>\n"
                ).replace(",", ".")
                if je_sat:
                    kandidati_sat.append((popust, usteda, kljuc, soba, msg, k["link"], k["slika"]))
                else:
                    rezultati.append((kljuc, soba, msg, k["link"], k["slika"]))
                    if len(rezultati) >= 2:
                        break
            if je_sat and kandidati_sat:
                kandidati_sat.sort(key=lambda x: (x[0], x[1]), reverse=True)
                _, _, kljuc, soba, msg, link, slika = kandidati_sat[0]
                rezultati.append((kljuc, soba, msg, link, slika))
        except Exception as e:
            print(f"[G3] {naziv_radnje} info: {str(e)[:60]}", flush=True)
        finally:
            await page.close()
    return rezultati

async def main():
    danas = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d")
    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    poslato = set(baza.get("_grupa3_poslato", []))
    sat_vec_poslat = (baza.get("_sat_poslato_datum") == danas)
    sem = asyncio.Semaphore(4)
    sve = []
    sat_lista = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="sr-RS"
        )
        zadaci = [skeniraj_radnju(sem, ctx, r, u, s, poslato, sat_vec_poslat) for r, u, s in PRODAVNICE_G3]
        odgovori = await asyncio.gather(*zadaci)
        for r_lista in odgovori:
            for item in r_lista:
                if item[0].startswith("g3|Watch.rs|"):
                    sat_lista.append(item)
                else:
                    sve.append(item)
        await browser.close()

    za_slanje = sat_lista[:1] + sve[:11]
    poslato_broj = 0
    for kljuc, soba, msg, link, slika in za_slanje:
        try:
            _rad.posalji_telegram(msg, soba_id=soba, link=link, slika=slika or None)
            poslato.add(kljuc)
            poslato_broj += 1
            if kljuc.startswith("g3|Watch.rs|"):
                sat_vec_poslat = True
            time.sleep(1.2)
        except Exception as e:
            print("[G3] Slanje info:", e, flush=True)

    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    baza["_grupa3_poslato"] = list(poslato)[-4000:]
    if sat_vec_poslat:
        baza["_sat_poslato_datum"] = danas
    json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"[G3] Zavrseno! Pronadjeno {len(za_slanje)}, poslato {poslato_broj} ponuda.", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
