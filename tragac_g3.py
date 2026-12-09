import asyncio, re
from playwright.async_api import async_playwright

async def main():
    radar_txt = open("radar.py", encoding="utf-8").read()
    svi = open("srpski_sajtovi_210.txt", encoding="utf-8").read().splitlines()
    kandidati = []
    for l in svi:
        m = re.search(r"https?://[^\s\)\"']+", l)
        if not m: continue
        u = m.group(0).rstrip("/.,;")
        dom = u.split("//", 1)[1].split("/")[0].replace("www.", "")
        if dom not in radar_txt and u not in kandidati:
            kandidati.append(u)

    print(f"Ukupno kandidata za Grupu 3: {len(kandidati)}")
    spremni = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="sr-RS"
        )
        for idx, url in enumerate(kandidati, 1):
            page = await ctx.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                await page.wait_for_timeout(3000)
                html = await page.content()
                title = (await page.title()).strip()
                linkovi = await page.eval_on_selector_all(
                    "a[href]",
                    "els => els.map(e => ({h: e.href, t: (e.innerText||'').trim()}))"
                )
                akc = [
                    x["h"] for x in linkovi
                    if any(k in (x["h"] + " " + x["t"]).lower() for k in ("akcij", "popust", "snizen", "snižen", "outlet", "rasprodaj", "promo", "sale"))
                    and x["h"].startswith("http")
                ]
                if len(html) > 5000 and akc and "just a moment" not in title.lower() and "attention required" not in title.lower():
                    dom = url.split("//", 1)[1].split("/")[0].replace("www.", "")
                    spremni.append(f"[G3] {dom} ({title[:40]}) -> {akc[0]}")
                    print(f"[{idx}/{len(kandidati)}] PROBIJENO: {dom} -> {akc[0]}")
                else:
                    print(f"[{idx}/{len(kandidati)}] BLOK/PRAZNO: {url}")
            except Exception as e:
                print(f"[{idx}/{len(kandidati)}] GRESKA: {url} ({str(e)[:40]})")
            finally:
                await page.close()
        await browser.close()

    with open("server_g3_spremni.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(spremni))
    print(f"GOTOVO! Probijeno ukupno {len(spremni)} sajtova iz Grupe 3.")

asyncio.run(main())
