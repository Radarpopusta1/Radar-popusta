import asyncio, re
from playwright.async_api import async_playwright

async def main():
    linije = open("server_g3_spremni.txt", encoding="utf-8").read().splitlines()
    mete = []
    for l in linije:
        if " -> " in l:
            naziv, url = l.split(" -> ", 1)
            mete.append((naziv.replace("[G3] ", "").strip(), url.strip()))

    print(f"Dubinska provera {len(mete)} akcijskih stranica...")
    rezultati = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="sr-RS"
        )
        for idx, (naziv, url) in enumerate(mete, 1):
            page = await ctx.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                await page.wait_for_timeout(3000)
                await page.evaluate("window.scrollBy(0, 1200)")
                await page.wait_for_timeout(1500)
                tekst = await page.inner_text("body")
                cene = re.findall(r"\b\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?\s*(?:rsd|din|дин)\b", tekst, re.I)
                redovi = [r.strip() for r in tekst.splitlines() if 15 < len(r.strip()) < 90]
                primeri = []
                for i, r in enumerate(redovi):
                    if re.search(r"\b\d{1,3}(?:[.,]\d{3})*\s*(?:rsd|din|дин)\b", r, re.I):
                        naslov = redovi[i-1] if i > 0 and not re.search(r"(?:rsd|din|дин)", redovi[i-1], re.I) else r
                        primer = f"{naslov[:45]} ({r[:25]})"
                        if primer not in primeri:
                            primeri.append(primer)
                        if len(primeri) >= 2:
                            break
                if len(cene) >= 3 and primeri:
                    lin = f"[OK - {len(cene)} cena] {naziv} | {url}\n   Primeri: {' ; '.join(primeri)}"
                    rezultati.append(lin)
                    print(f"[{idx}/{len(mete)}] OK ({len(cene)} cena): {naziv.split()[0]}")
                else:
                    print(f"[{idx}/{len(mete)}] NEMA PROIZVODA ({len(cene)} cena): {naziv.split()[0]}")
            except Exception as e:
                print(f"[{idx}/{len(mete)}] GRESKA: {naziv.split()[0]} ({str(e)[:35]})")
            finally:
                await page.close()
        await browser.close()

    with open("server_g3_proizvodi.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(rezultati))
    print(f"GOTOVO! Prave proizvode sa cenama daje {len(rezultati)} od {len(mete)} sajtova.")

asyncio.run(main())
