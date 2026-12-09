import asyncio, datetime, json, os, re
from playwright.async_api import async_playwright
import radar as _rad
from grupa3_js import TOP_BRENDOVI_SATOVA, ocisti_cenu

async def main():
    danas = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d")
    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    poslato = set(baza.get("_grupa3_poslato", []))

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="sr-RS"
        )

        # 1. NAJBOLJI SAT (Watch.rs -> soba 9)
        page1 = await ctx.new_page()
        await page1.goto("https://watch.rs", wait_until="domcontentloaded", timeout=25000)
        await page1.wait_for_timeout(3500)
        kartice_sat = await page1.evaluate("""() => {
            const els = document.querySelectorAll('article, .product, .product-item, .product-card, .item, [class*="product"]');
            const out = [];
            for (const el of els) {
                const txt = (el.innerText || '').trim();
                if (!/rsd|din/i.test(txt) || txt.length < 15 || txt.length > 500) continue;
                const a = el.querySelector('a[href]');
                const img = el.querySelector('img');
                const h = el.querySelector('h1, h2, h3, h4, .title, .name, [class*="name"], [class*="title"]');
                out.push({
                    naslov: (h ? h.innerText : (a ? a.innerText : '')).trim(),
                    tekst: txt,
                    link: a ? a.href : '',
                    slika: img ? (img.src || img.getAttribute('data-src') || '') : ''
                });
            }
            return out.slice(0, 100);
        }""")
        await page1.close()

        satovi = []
        for k in kartice_sat:
            naslov = re.sub(r"\s+", " ", k["naslov"]).strip()
            if len(naslov) < 6 or not any(b in naslov.lower() for b in TOP_BRENDOVI_SATOVA):
                continue
            cene = ocisti_cenu(k["tekst"])
            if len(cene) < 2:
                continue
            nova, stara = cene[0], cene[-1]
            if stara <= nova or nova > 28000:
                continue
            popust = round((1 - nova / stara) * 100)
            if popust < 25 or popust > 80 or not k["link"].startswith("http"):
                continue
            usteda = stara - nova
            satovi.append((popust, usteda, naslov, nova, stara, k["link"], k["slika"]))

        satovi.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if satovi:
            popust, usteda, naslov, nova, stara, link, slika = satovi[0]
            msg_sat = (
                f"⌚ <b>SAT DANA (-{popust}%) | Watch.rs</b>\n"
                f"📦 {naslov[:110]}\n"
                f"💰 Nova cena: <b>{nova:,.0f} RSD</b> (bila {stara:,.0f} RSD)\n"
                f"💵 Ušteda: <b>{usteda:,.0f} RSD</b>\n"
            ).replace(",", ".")
            _rad.posalji_telegram(msg_sat, soba_id=9, link=link, slika=slika or None)
            poslato.add(f"g3|Watch.rs|{naslov[:45].lower()}|{int(nova)}")
            baza["_sat_poslato_datum"] = danas
            print("Poslat sat:", naslov)

        # 2. NAJBOLJI ALAT (Okov -> soba 1188)
        page2 = await ctx.new_page()
        await page2.goto("https://okov.rs", wait_until="domcontentloaded", timeout=25000)
        await page2.wait_for_timeout(3500)
        kartice_alat = await page2.evaluate("""() => {
            const els = document.querySelectorAll('article, .product, .product-item, .product-card, .item, [class*="product"]');
            const out = [];
            for (const el of els) {
                const txt = (el.innerText || '').trim();
                if (!/rsd|din/i.test(txt) || txt.length < 15 || txt.length > 500) continue;
                const a = el.querySelector('a[href]');
                const img = el.querySelector('img');
                const h = el.querySelector('h1, h2, h3, h4, .title, .name, [class*="name"], [class*="title"]');
                out.push({
                    naslov: (h ? h.innerText : (a ? a.innerText : '')).trim(),
                    tekst: txt,
                    link: a ? a.href : '',
                    slika: img ? (img.src || img.getAttribute('data-src') || '') : ''
                });
            }
            return out.slice(0, 60);
        }""")
        await page2.close()
        await browser.close()

        alati = []
        for k in kartice_alat:
            naslov = re.sub(r"\s+", " ", k["naslov"]).strip()
            if len(naslov) < 6 or naslov.lower().startswith("besplatna dostava"):
                continue
            cene = ocisti_cenu(k["tekst"])
            if len(cene) < 2:
                continue
            nova, stara = cene[0], cene[-1]
            if stara <= nova or nova > 55000:
                continue
            popust = round((1 - nova / stara) * 100)
            if popust < 20 or popust > 80 or not k["link"].startswith("http"):
                continue
            kljuc = f"g3|Okov|{naslov[:45].lower()}|{int(nova)}"
            if kljuc in poslato:
                continue
            usteda = stara - nova
            alati.append((popust, usteda, naslov, nova, stara, k["link"], k["slika"], kljuc))

        alati.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if alati:
            popust, usteda, naslov, nova, stara, link, slika, kljuc = alati[0]
            msg_alat = (
                f"🔥 <b>-{popust}% | Okov</b>\n"
                f"📦 {naslov[:110]}\n"
                f"💰 Nova cena: <b>{nova:,.0f} RSD</b> (bila {stara:,.0f} RSD)\n"
                f"💵 Ušteda: <b>{usteda:,.0f} RSD</b>\n"
            ).replace(",", ".")
            _rad.posalji_telegram(msg_alat, soba_id=1188, link=link, slika=slika or None)
            poslato.add(kljuc)
            print("Poslat alat:", naslov)

    baza["_grupa3_poslato"] = list(poslato)[-4000:]
    json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)

asyncio.run(main())
