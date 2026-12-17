import csv, io, json, re, urllib.request
from radar import posalji_telegram

SOBA_MARKETI = 5
SOBA_APOTEKE = 274
BASE = "https://data.gov.rs"
PATH = "/api/1/datasets/?q="
UPITI = [
    BASE + PATH + "cenovnici&page_size=25",
    BASE + PATH + "%D1%86%D0%B5%D0%BD%D0%BE%D0%B2%D0%BD%D0%B8%D1%86%D0%B8&page_size=25",
    BASE + PATH + "%D1%82%D1%80%D0%B3%D0%BE%D0%B2%D0%B8%D0%BD&page_size=25",
    BASE + PATH + "apotek&page_size=15",
]

def ocisti_naziv(naziv):
    n = re.sub(r"\b\d{8,14}\b", "", str(naziv))
    n = re.sub(r"\s+", " ", n).strip(" -–|,")
    return n[:75]

def pokreni():
    kandidati_marketi = []
    kandidati_apoteke = []
    po_barkodu = {}
    vidjeni_ds = set()

    for api_url in UPITI:
        try:
            req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read(1500000).decode("utf-8", "ignore"))
        except Exception:
            continue
        for ds in data.get("data", [])[:5]:
            ds_id = ds.get("id", "")
            if ds_id in vidjeni_ds:
                continue
            vidjeni_ds.add(ds_id)
            naslov_ds = ds.get("title", "Market")
            lanac = naslov_ds.split("-")[0].split("(")[0].strip()[:28]
            je_apoteka = any(w in naslov_ds.lower() for w in ("apotek", "апотек", "benu", "jankovic", "lilly"))
            csv_res = [r for r in ds.get("resources", []) if str(r.get("format", "")).lower() == "csv" or str(r.get("url", "")).lower().endswith(".csv")]
            if not csv_res:
                continue
            csv_url = csv_res[-1].get("url", "")
            if not csv_url:
                continue
            try:
                raw = urllib.request.urlopen(urllib.request.Request(csv_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=5).read(1500000).decode("utf-8-sig", "ignore")
                delim = ";" if raw[:500].count(";") >= raw[:500].count(",") else ","
                reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
                for row in reader:
                    r_low = {str(k).lower().strip(): str(v).strip() for k, v in row.items() if k}
                    naziv = next((v for k, v in r_low.items() if any(x in k for x in ("naziv proizvoda", "naziv artikla", "artikal", "proizvod", "opis", "naziv", "ime", "назив", "артикал"))), "")
                    redovna = next((v for k, v in r_low.items() if any(x in k for x in ("redovn", "stara", "maloprodajn", "редовн", "стара"))), "")
                    akcija = next((v for k, v in r_low.items() if any(x in k for x in ("akcij", "snizen", "snižen", "popust", "акциј", "снижен"))), "")
                    ean = next((re.sub(r"\D", "", v) for k, v in r_low.items() if any(x in k for x in ("ean", "barkod", "bar_kod", "баркод", "шифра"))), "")
                    if not (naziv and (redovna or akcija)):
                        continue
                    try:
                        c_red = float(re.sub(r"[^\d.,]", "", redovna).replace(".", "").replace(",", ".")) if redovna else 0.0
                        c_akc = float(re.sub(r"[^\d.,]", "", akcija).replace(".", "").replace(",", ".")) if akcija else c_red
                    except Exception:
                        continue
                    c_akt = c_akc if c_akc > 40 else c_red
                    cist_naziv = ocisti_naziv(naziv)

                    if len(ean) in (8, 13) and 50 <= c_akt <= 12000 and not je_apoteka:
                        po_barkodu.setdefault(ean, []).append((int(round(c_akt)), lanac, cist_naziv, csv_url))

                    if c_red > c_akc > 40 and c_red < 15000:
                        pop = round((1 - c_akc / c_red) * 100)
                        if 25 <= pop <= 75:
                            usteda = int(round(c_red - c_akc))
                            stavka = (pop, usteda, cist_naziv, lanac, int(round(c_red)), int(round(c_akc)), csv_url)
                            if je_apoteka:
                                kandidati_apoteke.append(stavka)
                            else:
                                kandidati_marketi.append(stavka)
            except Exception:
                continue

    poslato = 0
    # 1. Poređenje istog proizvoda kroz 3+ lanca (po barkodu u pozadini, bez ispisa barkoda)
    poredjenja = []
    for ean, ponude in po_barkodu.items():
        po_lancu = {}
        for cena, lanac, cist_naziv, csv_url in ponude:
            if lanac not in po_lancu or cena < po_lancu[lanac][0]:
                po_lancu[lanac] = (cena, cist_naziv, csv_url)
        if len(po_lancu) >= 2:
            sortirano = sorted(po_lancu.items(), key=lambda x: x[1][0])
            min_lanac, (min_c, min_naziv, min_url) = sortirano[0]
            max_lanac, (max_c, _, _) = sortirano[-1]
            if max_c > min_c and (max_c - min_c) / max_c >= 0.18:
                poredjenja.append((max_c - min_c, min_naziv, sortirano, min_url, ean))

    poredjenja.sort(key=lambda x: x[0], reverse=True)
    for razlika, naziv, sortirano, min_url, ean in poredjenja[:2]:
        linije = [f"• <b>{l}</b>: <b>{c:,} RSD</b>".replace(",", ".") for l, (c, _, _) in sortirano[:4]]
        tekst = (
            f"⚖️ <b>ISTI PROIZVOD — GDE JE NAJJEFTINIJI DANAS</b>\n\n"
            f"📦 <b>{naziv}</b>\n" + "\n".join(linije) +
            f"\n\n💰 Razlika u ceni: <b>{razlika:,} RSD</b>\n#hrana #marketi #poredjenje"
        ).replace(",", ".")
        if posalji_telegram(tekst, soba_id=SOBA_MARKETI, link=f"{min_url}#cmp-{ean}"):
            poslato += 1

    # 2. Top akcije u marketima (Soba 5)
    kandidati_marketi.sort(key=lambda x: (x[0], x[1]), reverse=True)
    vidjeno = set()
    for pop, usteda, naziv, lanac, c_red, c_akc, csv_url in kandidati_marketi:
        kljuc = naziv.lower()[:28]
        if kljuc in vidjeno:
            continue
        vidjeno.add(kljuc)
        tekst = (
            f"🛒 <b>AKCIJA U MARKETU ({lanac}) -{pop}%</b>\n\n"
            f"📦 <b>{naziv}</b>\n"
            f"❌ Redovna cena: <s>{c_red:,} RSD</s>\n"
            f"✅ Akcijska cena: <b>{c_akc:,} RSD</b>\n"
            f"💰 Ušteda: <b>{usteda:,} RSD</b>\n"
            f"#hrana #marketi #akcija"
        ).replace(",", ".")
        if posalji_telegram(tekst, soba_id=SOBA_MARKETI, link=f"{csv_url}#{kljuc}"):
            poslato += 1
        if poslato >= 5:
            break

    # 3. Top akcije u apotekama (Soba 274)
    kandidati_apoteke.sort(key=lambda x: (x[0], x[1]), reverse=True)
    poslato_ap = 0
    for pop, usteda, naziv, lanac, c_red, c_akc, csv_url in kandidati_apoteke:
        kljuc = naziv.lower()[:28]
        if kljuc in vidjeno:
            continue
        vidjeno.add(kljuc)
        tekst = (
            f"💊 <b>APOTEKA AKCIJA ({lanac}) -{pop}%</b>\n\n"
            f"📦 <b>{naziv}</b>\n"
            f"❌ Redovna cena: <s>{c_red:,} RSD</s>\n"
            f"✅ Akcijska cena: <b>{c_akc:,} RSD</b>\n"
            f"💰 Ušteda: <b>{usteda:,} RSD</b>\n"
            f"#apoteka #zdravlje #popust"
        ).replace(",", ".")
        if posalji_telegram(tekst, soba_id=SOBA_APOTEKE, link=f"{csv_url}#{kljuc}"):
            poslato_ap += 1
        if poslato_ap >= 3:
            break

    # 4. Lokalni indeks najnižih cena za privatni bot
    try:
        indeks = []
        for pop, usteda, naziv, lanac, c_red, c_akc, csv_url in (kandidati_marketi[:80] + kandidati_apoteke[:40]):
            indeks.append({"naziv": naziv, "lanac": lanac, "cena": c_akc, "stara": c_red, "popust": pop, "link": csv_url})
        with open("marketi_danas.json", "w", encoding="utf-8") as f:
            json.dump(indeks, f, ensure_ascii=False)
    except Exception:
        pass

    print(f"DRZAVNI CENOVNICI POSLATO: {poslato + poslato_ap}")
    return poslato + poslato_ap

if __name__ == "__main__":
    pokreni()
