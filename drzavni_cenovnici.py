import csv, io, json, os, re, urllib.request

BARKOD_KES_FAJL = "barkod_kes.json"
BAZA_FAJL = "prodavnice_cene.json"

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
    import re
    for pref in ("ABV-", "ABV ", "REC.BENCKISER", "RECKITT BENCKISER", "DELHAIZE DOO", "DELHAIZE", "D.O.O.", "DOO", "A.D.", "AD "):
        txt = re.sub(re.escape(pref), "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bPCS\b", "kom", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bTABS\b", "tableta", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\s+", " ", txt).strip(" -.,")
    return txt.title() if txt.isupper() else txt

def prevedi_barkod(barkod, naziv_csv, marka_csv, kes):
    barkod = re.sub(r"\D", "", str(barkod or ""))
    pun_csv = f"{marka_csv} {naziv_csv}".strip() if marka_csv and marka_csv.lower() not in naziv_csv.lower() else naziv_csv.strip()
    _gen_kat = ("mlečni i mešoviti", "mlecni i mesoviti", "konditori i cerealije", "voće i povrće", "voce i povrce", "nije definisana", "sveže meso", "bezalkoholna pića", "kutija", "paket", "displej", "display", "karton")
    if len(barkod) in (8, 12, 13, 14):
        if barkod in kes:
            return kes[barkod]
        try:
            url = f"https://openfoodfacts.org{barkod}.json"
            req = urllib.request.Request(url, headers={"User-Agent": "radarpopusta/1.0"})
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
    if len(pun_csv.split()) >= 2 and len(pun_csv) >= 10 and not any(g in pun_csv.lower() for g in _gen_kat) and not any(x in pun_csv.upper() for x in ("PR.", "MLEC.", "PROIZ.", "ART.", "PAK.", "NIJE DEFINISANA", "VOĆE I POVRĆE", "MEŠOVITI", "MLEČNI I MEŠOVITI", "PROIZVODI, JAJA", "BOMBON", "ŽVAK", "ZVAK", "LIZAL", "BANANIC", "KVASAC", "ZAČIN", "ZACIN", "SO ", "ŠEĆER", "SECER")):
        return ocisti_srpski_naziv(pun_csv)
    return ""

def povuci_drzavne_linkove(limit_lanaca=8):
    izvori = [
        ("Prima Nova / Zlatan Trag", "https://primanova.rs/cene-proizvoda-primanova-zlatantrag.csv"),
        ("Svetofor Market", "https://svetofor.rs/wp-content/uploads/prices/cene_proizvoda_Beltorg_DOO.csv"),
        ("Uradi Sam Hemija", "https://data.gov.rs/sr/datasets/r/881886b4-a9d3-495f-94b1-312c080fcde0"),
        ("dm drogerie markt", "https://data.gov.rs/sr/datasets/r/796d17e2-fa90-4e06-9b58-f25bf381c027"),
    ]
    return izvori[:limit_lanaca]

def pokreni_drzavne():
    import radar as _rad_dc
    posalji_telegram = lambda *a, **kw: _rad_dc.posalji_telegram(*a, **kw)
    proveri_eponuda_cenu = lambda *a, **kw: _rad_dc.proveri_eponuda_cenu(*a, **kw)
    baza = ucitaj_json(BAZA_FAJL)
    drz_cene = baza.setdefault("_drzavni_ean", {})
    drz_poslato = set(baza.setdefault("_drzavni_poslato", []))
    kes = ucitaj_json(BARKOD_KES_FAJL)

    izvori = povuci_drzavne_linkove(limit_lanaca=12)
    print(f"Pronadjeno drzavnih CSV cenovnika: {len(izvori)}", flush=True)

    kandidati = []
    dopuna_g1 = []
    for lanac, url in izvori:
        if lanac == "dm drogerie markt":
            try:
                import csv as _csv_dm, io as _io_dm, urllib.request as _ur_dm
                _req_dm = _ur_dm.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                _raw_dm = _ur_dm.urlopen(_req_dm, timeout=25).read().decode("utf-8", errors="ignore")
                _rdr_dm = _csv_dm.DictReader(_io_dm.StringIO(_raw_dm), delimiter=";")
                _vidjeno_dm = set()
                for _r_dm in _rdr_dm:
                    _bk = "".join(c for c in (_r_dm.get("Barkod proizvoda") or "") if c.isdigit())
                    if len(_bk) < 8 or _bk in _vidjeno_dm: continue
                    _vidjeno_dm.add(_bk)
                    try:
                        _red = float((_r_dm.get("Redovna cena") or "0").replace(",", "."))
                        _sniz = float((_r_dm.get("Snižena cena") or "0").replace(",", "."))
                    except Exception:
                        continue
                    if _sniz >= 150 and _red > _sniz * 1.12:
                        _pop = round((1 - _sniz / _red) * 100)
                        if _pop > 75: continue
                        _mrk = (_r_dm.get("Robna marka") or "").strip()
                        _nz = (_r_dm.get("Naziv proizvoda") or "").strip()
                        _pun = f"{_mrk} {_nz}".strip() if _mrk and _mrk.lower() not in _nz.lower() else _nz
                        _kat = (_r_dm.get("KATEGORIJA") or "").lower()
                        _sb = 274 if any(w in _kat for w in ("zdravlj", "suplement", "protein", "vitamin")) else 3
                        _klj = f"dm drogerie markt:{_bk}"
                        if _klj not in drz_poslato:
                            kandidati.append((_pop, _pun, _red, _sniz, "dm drogerie markt", _bk, _sb, _klj))
            except Exception as _e_dm:
                print("dm greska:", _e_dm)
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=12).read(1_500_000).decode("utf-8-sig", errors="ignore")
            sep = ";" if raw.count(";") > raw.count(",") else ","
            reader = csv.DictReader(io.StringIO(raw), delimiter=sep)
            brojac_reda = 0
            for row in reader:
                brojac_reda += 1
                if brojac_reda > 1200:
                    break
                kljucevi = {k.lower().strip(): (v or "").strip() for k, v in row.items() if k}
                barkod = next((v for k, v in kljucevi.items() if "barkod" in k or "ean" in k or "gtin" in k), "")
                naziv = next((v for k, v in kljucevi.items() if ("naziv" in k or "назив" in k) and "kategor" not in k and "категор" not in k and "mark" not in k and "марк" not in k), "")
                marka = next((v for k, v in kljucevi.items() if "marka" in k or "марка" in k or "brend" in k), "")
                if "nije definisana" in marka.lower(): marka = "" 
                kat = next((v for k, v in kljucevi.items() if "kategor" in k or "категор" in k), "")
                vrsta = next((v for k, v in kljucevi.items() if "vrsta" in k or "врста" in k), "")
                cena_s = next((v for k, v in kljucevi.items() if ("cena" in k or "цена" in k) and "jedin" not in k and "једин" not in k), "")
                if not barkod or not cena_s or len(set(re.sub(r"\D", "", barkod))) <= 2 or re.sub(r"\D", "", barkod).startswith("0000"):
                    continue
                try:
                    cena = float(re.sub(r"[^\d.,]", "", cena_s).replace(".", "").replace(",", "."))
                except Exception:
                    continue
                if cena < 70 or cena > 1900:
                    continue

                kljuc_ean = f"{lanac}:{barkod}"
                stara = drz_cene.get(kljuc_ean, 0)
                if stara == 0:
                    drz_cene[kljuc_ean] = cena
                    continue
                if cena < stara * 0.85 and cena >= stara * 0.35:
                    popust = round(((stara - cena) / stara) * 100)
                    pun_naziv = prevedi_barkod(barkod, naziv, marka, kes)
                    if not pun_naziv or kljuc_ean in drz_poslato:
                        drz_cene[kljuc_ean] = cena
                        continue
                    soba = 274 if any(w in (kat + " " + lanac).lower() for w in ("apotek", "lek", "zdravl", "vitamin", "benu", "lilly", "drmax")) else 5
                    kandidati.append((popust, pun_naziv, stara, cena, lanac, barkod, soba, kljuc_ean))
                if len(dopuna_g1) < 50 and any(w in (naziv + " " + marka).lower() for w in ("kafa","nescafe","jacobs","grand","doncafe","lavazza","ariel","persil","lenor","silan","fairy","finish","somat","zewa","perfex","ulje","maslinov","prsut","pršut","kulen","pecenic","pečenic","kackavalj","kačkavalj","tunjevin","rio mare","milka","ferrero","raffaello","bajadera","plazma","nutella","pampers","violeta","aptamil","hipp","кафа","гранд","донцафе","ариел","персил","ленор","фејри","финиш","уље","пршут","кулен","качкаваљ","туњевин","милка","плазма","нутела","памперс","виолета","mleko","jogurt","maslac","pavlak","sir ","piletin","file ","testen","spaget","pirinac","pirinač","brasno","brašno","keks","sok ","млеко","јогурт","маслац","павлак","пилетин","тестен","пиринач","брашно","кекс")):
                    _ime_g1 = ocisti_srpski_naziv(f"{marka} {naziv}".strip() if marka and marka.lower() not in naziv.lower() else naziv.strip())
                    if len(_ime_g1) >= 6:
                        dopuna_g1.append((0, _ime_g1, 0, cena, lanac, barkod, 5, kljuc_ean))
                drz_cene[kljuc_ean] = cena
        except Exception as e:
            print(f"Preskocen {lanac}: {e}", flush=True)

    NIV1 = ("kafa", "nescafe", "jacobs", "grand", "doncafe", "lavazza", "ariel", "persil", "lenor", "silan", "fairy", "finish", "somat", "zewa", "perfex", "ulje", "maslinov", "prsut", "pršut", "kulen", "pecenic", "pečenic", "kackavalj", "kačkavalj", "tunjevin", "rio mare", "milka", "ferrero", "raffaello", "bajadera", "plazma", "nutella", "pampers", "violeta", "aptamil", "hipp")
    kandidati.sort(key=lambda x: (1 if any(w in x[1].lower() for w in NIV1) else 0, x[0]), reverse=True)
    poslato = 0
    import datetime as _dt_k
    _bg_k = _dt_k.datetime.now(_dt_k.timezone(_dt_k.timedelta(hours=1)))
    _je_katalog_termin = (_bg_k.weekday() in (0, 3) and 8 <= _bg_k.hour <= 10 and baza.get("_katalog_dan") != _bg_k.strftime("%Y-%m-%d"))
    _dm_lista = [k for k in kandidati if k[4] == "dm drogerie markt"]
    _ostali_lista = [k for k in kandidati if k[4] != "dm drogerie markt"]
    _akc_plafoni = {"ulje": 155, "mleko": 115, "jogurt": 135, "maslac": 320, "pavlak": 95, "plazma": 165, "milka": 135, "nutella": 490, "tunjevin": 195, "rio mare": 450, "kafa": 310, "nescafe": 420, "grand": 310, "doncafe": 310, "jacobs": 450, "ariel": 1350, "persil": 1350, "lenor": 350, "silan": 350, "fairy": 240, "finish": 1250, "somat": 1250, "zewa": 450, "perfex": 360, "pampers": 1550, "violeta": 420, "prsut": 490, "kulen": 450, "kackavalj": 450, "piletin": 480, "brasno": 75, "pirinac": 160, "spaget": 110, "testen": 110}
    if not _ostali_lista and dopuna_g1:
        _jg1 = [d for d in dopuna_g1 if d[6] not in drz_poslato and any(k in d[1].lower() and d[3] <= p for k, p in _akc_plafoni.items())]
        _jg1.sort(key=lambda x: x[3])
        _ostali_lista = _jg1[:1]
    _za_slanje = [] if _je_katalog_termin else _ostali_lista[:1]
    if _bg_k.hour in (10, 11, 18, 19) and baza.get("_dm_slot") != f"{_bg_k.strftime('%Y-%m-%d')}_{_bg_k.hour // 6}":
        _dm_ok = []
        for _dm_it in _dm_lista:
            _n_dm = _dm_it[1].lower()
            _ima_jeftinije_aff = any(
                v_aff > 0 and _dm_it[3] >= v_aff * 0.90 and all(w in k_aff.lower() for w in _n_dm.split()[:2])
                for k_aff, v_aff in baza.items() if isinstance(v_aff, (int, float))
            )
            if not _ima_jeftinije_aff:
                _dm_ok.append(_dm_it)
            if len(_dm_ok) >= 2:
                break
        if _dm_ok:
            _za_slanje.extend(_dm_ok)
            baza["_dm_slot"] = f"{_bg_k.strftime('%Y-%m-%d')}_{_bg_k.hour // 6}"
    for popust, pun_naziv, stara, cena, lanac, barkod, soba, kljuc_ean in _za_slanje:
        iko = "💊" if soba == 274 else "🛒"
        tag = ("#dm #drogerija #kozmetika #akcija\nPodeli sobu: https://t.me/radarpopusta/750") if 'dm drogerie' in lanac else ("#apoteke #zdravlje" if soba == 274 else "#hrana #marketi #akcija")
        if stara == 0: stara = cena
        usteda = stara - cena
        msg = (
            f"🏛️ <b>ZVANIČNI CENOVNIK ({lanac}) -{popust}%</b>\n\n"
            f"{chr(0x1f484) if 'dm drogerie' in lanac else chr(0x1f6d2)} <b>{pun_naziv}</b>\n"
            f"❌ Prethodna cena: <s>{stara:,.0f} RSD</s>\n"
            f"✅ Nova cena: <b>{cena:,.0f} RSD</b>\n"
            f"💰 Ušteda: <b>{usteda:,.0f} RSD</b>\n"
            f"🔢 Barkod (EAN): <code>{barkod}</code>\n"
        + tag
        )
        _ok_d, _zn_d = proveri_eponuda_cenu(pun_naziv, cena, min_prag=1500)
        if soba != 5 and not _ok_d and stara > 0:
            continue
        if _zn_d:
            msg = _zn_d + msg
        _b_map = {"maxi": "maxi.png", "idea": "idea.png", "roda": "roda.png", "lidl": "lidl.png", "dis": "dis.png", "univer": "univerexport.png", "dm": "dm.png", "svetofor": "svetofor.png", "prima": "primanova.png"}
        _b_slika = next((f"brend_baneri/{v}" for k, v in _b_map.items() if k in lanac.lower()), None)
        posalji_telegram(msg, soba_id=soba, slika=_b_slika)
        drz_poslato.add(kljuc_ean)
        poslato += 1

    import datetime
    _sad_bg = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    _dan_kljuc = _sad_bg.strftime("%Y-%m-%d")
    if _sad_bg.weekday() in (0, 3) and 8 <= _sad_bg.hour <= 10 and baza.get("_katalog_dan") != _dan_kljuc:
        _naj_po_ean = {}
        for item_k in kandidati:
            pop_k, naz_k, st_k, cn_k, lan_k, bar_k, sob_k, _ = item_k
            if sob_k != 5 or not any(w in naz_k.lower() for w in NIV1):
                continue
            if bar_k not in _naj_po_ean or cn_k < _naj_po_ean[bar_k][3]:
                _naj_po_ean[bar_k] = item_k
        if len(_naj_po_ean) < 7:
            _pobednici = sorted(_naj_po_ean.values(), key=lambda x: (1 if x[0] > 0 else 0, x[0], -x[3]), reverse=True)
        _stavke = []
        for idx_k, (pop_k, naz_k, st_k, cn_k, lan_k, bar_k, sob_k, _) in enumerate(_pobednici[:7], 1):
            if pop_k > 0 and st_k > cn_k:
                _stavke.append(f"{idx_k}️⃣ <b>{naz_k}</b> — <b>{lan_k}</b>\n   ✅ <b>{cn_k:,.0f} RSD</b> <s>{st_k:,.0f}</s> (-{pop_k}%, ušteda {(st_k-cn_k):,.0f} RSD)")
            else:
                _stavke.append(f"{idx_k}️⃣ <b>{naz_k}</b> — <b>{lan_k}</b>\n   ✅ Najniža cena: <b>{cn_k:,.0f} RSD</b>")
        if len(_stavke) >= 1:
            _dan_naziv = "PONEDELJAK" if _sad_bg.weekday() == 0 else "ČETVRTAK"
            _katalog_msg = (
                f"📰 <b>TOP 7 NAJJEFTINIJIH AKCIJA U MARKETIMA ({_dan_naziv})</b>\n"
                "<i>Najniže cene iz zvaničnih cenovnika:</i>\n👉 https://t.me/radarpopusta/5/745/745/726\n\n"
                + "\n\n".join(_stavke)
                
            )
            posalji_telegram(_katalog_msg, soba_id=5)
            baza["_katalog_dan"] = _dan_kljuc
            for _it_p in _pobednici[:7]: drz_poslato.add(_it_p[7])
    baza["_drzavni_poslato"] = list(drz_poslato)[-2000:]
    sacuvaj_json(BAZA_FAJL, baza)
    sacuvaj_json(BARKOD_KES_FAJL, kes)
    print(f"DRZAVNI CENOVNICI POSLATO: {poslato} (praceno barkodova: {len(drz_cene)})", flush=True)

if __name__ == "__main__":
    pokreni_drzavne()
