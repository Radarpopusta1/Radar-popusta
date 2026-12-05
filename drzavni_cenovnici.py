import csv, datetime, io, json, os, re, urllib.request

BARKOD_KES_FAJL = "barkod_kes.json"
BAZA_FAJL = "prodavnice_cene.json"
SOBA_HRANA_LINK = "https://t.me" + "5"

NIV1 = ("kafa", "nescafe", "jacobs", "grand", "doncafe", "lavazza", "ariel", "persil", "lenor", "silan", "fairy", "finish", "somat", "zewa", "perfex", "ulje", "maslinov", "prsut", "pršut", "kulen", "pecenic", "pečenic", "kackavalj", "kačkavalj", "tunjevin", "rio mare", "milka", "ferrero", "raffaello", "bajadera", "plazma", "nutella", "pampers", "violeta", "aptamil", "hipp")
NIV1_APOTEKA = ("la roche", "eucerin", "bioderma", "vichy", "avene", "uriage", "cerave", "sebamed", "solgar", "terranova", "orthomol", "doppelherz", "centrum", "natural wealth", "bivits", "magnezijum", "vitamin", "omega", "probiotik", "bulardi", "linex", "flobian", "kolagen", "yasenka", "omron", "mustela", "bepanthen", "curaprox", "sensodyne")
BLOK_RECI = ("PR.", "MLEC.", "PROIZ.", "ART.", "PAK.", "NIJE DEFINISANA", "VOĆE I POVRĆE", "MEŠOVITI", "MLEČNI I MEŠOVITI", "PROIZVODI, JAJA", "BOMBON", "ŽVAK", "ZVAK", "LIZAL", "BANANIC", "KVASAC", "ZAČIN", "ZACIN", "SO ", "ŠEĆER", "SECER", "ŠPRIC", "IGLA", "ZAVOJ", "GAZA", "FLASTER", "AMPUL", "10G", "20G", "30G", "10GR", "20GR", "200ML", "200 ML", "30/1", "JAJA", "DEDA MRAZ", "KUTIJA", "PAKET", "DISPLEJ", "DISPLAY", "KARTON")

def ucitaj_json(f):
    if os.path.exists(f):
        try:
            return json.load(open(f, encoding="utf-8"))
        except Exception:
            pass
    return {}

def sacuvaj_json(f, data):
    json.dump(data, open(f, "w", encoding="utf-8"), ensure_ascii=False)

def ocisti_srpski_naziv(txt):
    for pref in ("ABV-", "ABV ", "REC.BENCKISER", "RECKITT BENCKISER", "DELHAIZE DOO", "DELHAIZE", "D.O.O.", "DOO", "A.D.", "AD "):
        txt = re.sub(re.escape(pref), "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bPCS\b", "kom", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bTABS\b", "tableta", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\s+", " ", txt).strip(" -.,")
    return txt.title() if txt.isupper() else txt

def prevedi_barkod(barkod, naziv_csv, marka_csv, kes):
    barkod = re.sub(r"\D", "", str(barkod or ""))
    pun_csv = f"{marka_csv} {naziv_csv}".strip() if marka_csv and marka_csv.lower() not in naziv_csv.lower() else naziv_csv.strip()
    gen_kat = ("mlečni i mešoviti", "mlecni i mesoviti", "konditori i cerealije", "voće i povrće", "voce i povrce", "nije definisana", "sveže meso", "bezalkoholna pića", "kutija", "paket", "displej", "display", "karton")
    if len(barkod) in (8, 12, 13, 14):
        if barkod in kes:
            return ocisti_srpski_naziv(kes[barkod])
        try:
            url = f"https://openfoodfacts.org{barkod}.json"
            req = urllib.request.Request(url, headers={"User-Agent": "RadarPopustaSrbija/1.0"})
            res = json.loads(urllib.request.urlopen(req, timeout=3).read().decode("utf-8", errors="ignore"))
            if res.get("status") == 1:
                p = res.get("product", {})
                ime = p.get("product_name_sr") or p.get("product_name") or ""
                br = (p.get("brands") or "").split(",")[0].strip()
                kolicina = p.get("quantity") or ""
                spojeno = " ".join(x for x in [br, ime, kolicina] if x).strip()
                if len(spojeno) >= 6:
                    kes[barkod] = spojeno
                    return ocisti_srpski_naziv(spojeno)
        except Exception:
            pass
    if len(pun_csv.split()) >= 2 and len(pun_csv) >= 10 and not any(g in pun_csv.lower() for g in gen_kat) and not any(x in pun_csv.upper() for x in BLOK_RECI):
        return ocisti_srpski_naziv(pun_csv)
    return ""

def povuci_drzavne_linkove():
    return [
        ("Prima Nova / Zlatan Trag", "https://primanova.rs"),
        ("Svetofor Market", "https://svetofor.rs"),
        ("VUM Marketi", "https://vumdoo.com"),
        ("Uradi Sam Hemija", "https://data.gov.rs"),
    ]

def pokreni_drzavne(test_katalog=False):
    from radar import posalji_telegram, proveri_eponuda_cenu
    baza = ucitaj_json(BAZA_FAJL)
    drz_cene = baza.setdefault("_drzavni_ean", {})
    drz_poslato = set(baza.setdefault("_drzavni_poslato", []))
    kes = ucitaj_json(BARKOD_KES_FAJL)
    izvori = povuci_drzavne_linkove()
    print(f"Pronadjeno drzavnih CSV cenovnika: {len(izvori)}", flush=True)

    kandidati, sve_grupa1 = [], []
    for lanac, url in izvori:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=12).read(1_500_000).decode("utf-8-sig", errors="ignore")
            sep = ";" if raw.count(";") > raw.count(",") else ","
            for idx_r, row in enumerate(csv.DictReader(io.StringIO(raw), delimiter=sep)):
                if idx_r > 1200:
                    break
                klj = {k.lower().strip(): (v or "").strip() for k, v in row.items() if k}
                barkod = next((v for k, v in klj.items() if "barkod" in k or "ean" in k or "gtin" in k), "")
                naziv = next((v for k, v in klj.items() if ("naziv" in k or "назив" in k) and "kategor" not in k and "категор" not in k and "mark" not in k and "марк" not in k), "")
                marka = next((v for k, v in klj.items() if "marka" in k or "марка" in k or "brend" in k), "")
                if "nije definisana" in marka.lower():
                    marka = ""
                kat = next((v for k, v in klj.items() if "kategor" in k or "категор" in k), "")
                cena_s = next((v for k, v in klj.items() if ("cena" in k or "цена" in k) and "jedin" not in k and "једин" not in k), "")
                cist_ean = re.sub(r"\D", "", barkod)
                if not cist_ean or not cena_s or len(set(cist_ean)) <= 2 or cist_ean.startswith("0000"):
                    continue
                try:
                    cena = float(re.sub(r"[^\d.,]", "", cena_s).replace(".", "").replace(",", "."))
                except Exception:
                    continue
                if cena < 350 or cena > 1900:
                    continue

                kljuc_ean = f"{lanac}:{cist_ean}"
                stara = drz_cene.get(kljuc_ean, 0)
                if stara > 0 and cena < stara * 0.85 and cena >= stara * 0.35:
                    popust = round(((stara - cena) / stara) * 100)
                    pun_naziv = prevedi_barkod(cist_ean, naziv, marka, kes)
                    if pun_naziv and kljuc_ean not in drz_poslato:
                        soba = 274 if any(w in (kat + " " + lanac).lower() for w in ("apotek", "lek", "zdravl", "vitamin", "benu", "lilly", "drmax")) else 5
                        kandidati.append((popust, pun_naziv, stara, cena, lanac, cist_ean, soba, kljuc_ean))
                if len(sve_grupa1) < 35 and (cist_ean in kes or any(w in (naziv + " " + marka).lower() for w in NIV1)):
                    pb = prevedi_barkod(cist_ean, naziv, marka, kes)
                    if pb and any(w in pb.lower() for w in NIV1):
                        sve_grupa1.append((0, pb, 0, cena, lanac, cist_ean, 5, kljuc_ean))
                drz_cene[kljuc_ean] = cena
        except Exception as e:
            print(f"Preskocen {lanac}: {e}", flush=True)

    kandidati.sort(key=lambda x: (1 if any(w in x[1].lower() for w in (NIV1 + NIV1_APOTEKA)) else 0, x[0]), reverse=True)
    poslato = 0
    for popust, pun_naziv, stara, cena, lanac, barkod, soba, kljuc_ean in kandidati[:2]:
        ok_d, zn_d = proveri_eponuda_cenu(pun_naziv, cena, min_prag=300)
        if not ok_d:
            continue
        iko = "💊" if soba == 274 else "🛒"
        tag = "#apoteke #zdravlje" if soba == 274 else "#hrana #marketi #akcija"
        msg = f"{zn_d}🏛️ <b>ZVANIČNI CENOVNIK ({lanac}) -{popust}%</b>\n\n{iko} <b>{pun_naziv}</b>\n❌ Prethodna cena: <s>{stara:,.0f} RSD</s>\n✅ Nova cena: <b>{cena:,.0f} RSD</b>\n💰 Ušteda: <b>{(stara - cena):,.0f} RSD</b>\n🔢 Barkod (EAN): <code>{barkod}</code>\n{tag}"
        posalji_telegram(msg, soba_id=soba)
        drz_poslato.add(kljuc_ean)
        poslato += 1

    sad_bg = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    dan_kljuc = sad_bg.strftime("%Y-%m-%d")
    if test_katalog or (sad_bg.weekday() in (0, 3) and 8 <= sad_bg.hour <= 10 and baza.get("_katalog_dan") != dan_kljuc):
        naj_po_ean = {}
        for item_k in (kandidati + sve_grupa1):
            if item_k[6] != 5 or not any(w in item_k[1].lower() for w in NIV1):
                continue
            bar_k, cn_k = item_k[5], item_k[3]
            if bar_k not in naj_po_ean or cn_k < naj_po_ean[bar_k][3]:
                naj_po_ean[bar_k] = item_k
        pobednici = sorted(naj_po_ean.values(), key=lambda x: (1 if x[0] > 0 else 0, x[0], -x[3]), reverse=True)
        stavke = []
        for idx_k, (pop_k, naz_k, st_k, cn_k, lan_k, _, _, _) in enumerate(pobednici[:7], 1):
            if pop_k > 0 and st_k > cn_k:
                stavke.append(f"{idx_k}️⃣ <b>{naz_k}</b> — <b>{lan_k}</b>\n   ✅ <b>{cn_k:,.0f} RSD</b> <s>{st_k:,.0f}</s> (-{pop_k}%, ušteda {(st_k-cn_k):,.0f} RSD)")
            else:
                stavke.append(f"{idx_k}️⃣ <b>{naz_k}</b> — <b>{lan_k}</b>\n   ✅ Najniža cena: <b>{cn_k:,.0f} RSD</b>")
        if stavke:
            dan_naziv = "PONEDELJAK" if sad_bg.weekday() == 0 else "ČETVRTAK"
            katalog_msg = f"📰 <b>TOP 7 NAJJEFTINIJIH AKCIJA U MARKETIMA ({dan_naziv})</b>\n<i>Najniže cene iz zvaničnih cenovnika:</i>\n👉 {SOBA_HRANA_LINK}\n\n" + "\n\n".join(stavke) + "\n\n👇 <b>Pošalji prijatelju da i on uštedi!</b>\n#katalog #akcije #marketi #usteda"
            posalji_telegram(katalog_msg, soba_id=5)
            if not test_katalog:
                baza["_katalog_dan"] = dan_kljuc

    baza["_drzavni_poslato"] = list(drz_poslato)[-2000:]
    sacuvaj_json(BAZA_FAJL, baza)
    sacuvaj_json(BARKOD_KES_FAJL, kes)
    print(f"DRZAVNI CENOVNICI POSLATO: {poslato} (praceno barkodova: {len(drz_cene)})", flush=True)

if __name__ == "__main__":
    import sys
    pokreni_drzavne(test_katalog=("--test-katalog" in sys.argv))
