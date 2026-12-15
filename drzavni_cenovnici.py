import csv, io, json, re, urllib.request
from radar import posalji_telegram

SOBA_MARKETI = 5
UPITI = ['https://data.gov.rs/api/1/datasets/?q=cenovnici&page_size=20', 'https://data.gov.rs/api/1/datasets/?q=%D1%86%D0%B5%D0%BD%D0%BE%D0%B2%D0%BD%D0%B8%D1%86%D0%B8&page_size=20', 'https://data.gov.rs/api/1/datasets/?q=%D1%82%D1%80%D0%B3%D0%BE%D0%B2%D0%B8%D0%BD&page_size=20']

def ocisti_naziv(naziv):
    n = re.sub(r"\b\d{8,14}\b", "", str(naziv))
    n = re.sub(r"\s+", " ", n).strip(" -–|,")
    return n[:75]

def pokreni():
    kandidati = []
    vidjeni_ds = set()
    for api_url in UPITI:
        try:
            req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8", "ignore"))
        except Exception:
            continue
        for ds in data.get("data", [])[:15]:
            ds_id = ds.get("id", "")
            if ds_id in vidjeni_ds:
                continue
            vidjeni_ds.add(ds_id)
            lanac = ds.get("title", "Market").split("-")[0].split("(")[0].strip()[:28]
            csv_res = [r for r in ds.get("resources", []) if str(r.get("format", "")).lower() == "csv" or str(r.get("url", "")).lower().endswith(".csv")]
            if not csv_res:
                continue
            csv_url = csv_res[-1].get("url", "")
            if not csv_url:
                continue
            try:
                raw = urllib.request.urlopen(urllib.request.Request(csv_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10).read().decode("utf-8-sig", "ignore")
                delim = ";" if raw[:500].count(";") >= raw[:500].count(",") else ","
                reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
                for row in reader:
                    r_low = {str(k).lower().strip(): str(v).strip() for k, v in row.items() if k}
                    naziv = next((v for k, v in r_low.items() if any(x in k for x in ("naziv", "artikal", "proizvod", "ime", "назив", "артикал"))), "")
                    redovna = next((v for k, v in r_low.items() if any(x in k for x in ("redovn", "stara", "maloprodajn", "редовн", "стара"))), "")
                    akcija = next((v for k, v in r_low.items() if any(x in k for x in ("akcij", "snizen", "snižen", "popust", "акциј", "снижен"))), "")
                    if not (naziv and redovna and akcija):
                        continue
                    try:
                        c_red = float(re.sub(r"[^\d.,]", "", redovna).replace(".", "").replace(",", "."))
                        c_akc = float(re.sub(r"[^\d.,]", "", akcija).replace(".", "").replace(",", "."))
                    except Exception:
                        continue
                    if c_red > c_akc > 40 and c_red < 15000:
                        pop = round((1 - c_akc / c_red) * 100)
                        if 25 <= pop <= 75:
                            usteda = int(round(c_red - c_akc))
                            kandidati.append((pop, usteda, ocisti_naziv(naziv), lanac, int(round(c_red)), int(round(c_akc)), csv_url))
            except Exception:
                continue

    kandidati.sort(key=lambda x: (x[0], x[1]), reverse=True)
    poslato = 0
    vidjeno = set()
    for pop, usteda, naziv, lanac, c_red, c_akc, csv_url in kandidati:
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
    print(f"DRZAVNI CENOVNICI POSLATO: {poslato}")
    return poslato

if __name__ == "__main__":
    pokreni()
