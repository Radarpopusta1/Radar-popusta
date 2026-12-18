import json, os, re, time, urllib.parse
import radar_baza

SINONIMI = {
    "tv": ["televizor", "smart tv", "uhd", "qled"],
    "televizor": ["tv", "smart tv"],
    "patike": ["patika", "obuca"],
    "patika": ["patike"],
    "telefon": ["smartfon", "mobilni", "iphone", "galaxy", "redmi"],
    "friteza": ["air fryer", "airfryer"],
    "frizider": ["frižider", "kombinovani"],
    "masina": ["mašina", "ves masina", "pranje"],
    "kafa": ["espresso", "nescafe", "jacobs", "grand"],
    "pelene": ["pampers", "violeta"],
}

AFFILIATE_DOMENI = (
    "dognet", "anrdoezrs", "dpbolvw", "jdoqocy", "tkqlhce", "kqzyfj",
    "tp.media", "aviasales", "yesim", "shoppster", "gymbeam", "autogume",
    "emmezeta", "hespo", "lapiel", "reserved", "mohito", "cropp", "zepter", "booking"
)

def ime_radnje(prod, link):
    p = str(prod or "").strip()
    if p and p.lower() != "web shop":
        return p
    m = re.search(r"https?://(?:www\.)?([^/]+)", str(link or ""))
    if m:
        dom = m.group(1).split(".")[0]
        return dom.upper() if len(dom) <= 4 else dom.capitalize()
    return "Web Shop"

def _aff_link(link, prodavnica=""):
    if not link:
        return ""
    l_low = link.lower()
    if any(d in l_low for d in AFFILIATE_DOMENI) and ("utm_" in l_low or "a_aid=" in l_low or "dognet" in l_low or "tp.media" in l_low):
        return link
    try:
        import radar
        for fn_name in ("napravi_affiliate_link", "dodaj_affiliate_tag", "affiliate_link"):
            fn = getattr(radar, fn_name, None)
            if callable(fn):
                res = fn(link)
                if res:
                    return res
    except Exception:
        pass
    if "shoppster.rs" in l_low and "a_aid=" not in l_low:
        sep = "&" if "?" in link else "?"
        return f"{link}{sep}a_aid=radarpopusta&utm_source=dognet&utm_medium=affiliate"
    if "gymbeam.rs" in l_low and "a_aid=" not in l_low:
        sep = "&" if "?" in link else "?"
        return f"{link}{sep}a_aid=radarpopusta&utm_source=dognet&utm_medium=affiliate"
    return link

def je_affiliate(link, prodavnica=""):
    s = f"{link} {prodavnica}".lower()
    return any(d in s for d in AFFILIATE_DOMENI)

def parsiraj_upit(tekst):
    raw = str(tekst).strip()
    raw = re.sub(r"^/?prati\s+", "", raw, flags=re.I).strip()
    budzet = None
    m = re.search(r"(?:ispod|do|manje\s+od|<|<=)\s*(\d[\d\.\s]*)\s*(?:rsd|din|dinara|e|eur)?", raw, flags=re.I)
    if m:
        cifra = re.sub(r"\D", "", m.group(1))
        if cifra:
            budzet = int(cifra)
        raw = (raw[:m.start()] + " " + raw[m.end():]).strip()
    raw = re.sub(r"\s+", " ", raw).strip(" -–|,.")
    return raw.lower(), budzet

def prosiri_pojmove(pojam):
    norm = radar_baza.norm_tekst(pojam)
    reci = [w for w in norm.split() if len(w) >= 2]
    varijante = [norm]
    if len(reci) == 1 and reci[0] in SINONIMI:
        for sin in SINONIMI[reci[0]]:
            varijante.append(radar_baza.norm_tekst(sin))
    return list(dict.fromkeys(varijante))

def nadji_70_30_ponude(pojam, budzet=None, max_ukupno=15):
    if str(pojam).upper().startswith("AVIO:"):
        delovi = str(pojam).split(":", 2)
        dest = delovi[1] if len(delovi) > 1 else "MIL"
        datum = delovi[2] if len(delovi) > 2 else ""
        av_tok = os.environ.get("AVIASALES_TOKEN") or os.environ.get("TRAVELPAYOUTS_TOKEN") or ""
        if not av_tok:
            return [], 0
        try:
            import urllib.request
            q = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates" + f"?origin=BEG&destination={dest}&currency=eur&sorting=price&limit=1&token={av_tok}"
            if datum:
                q += f"&departure_at={datum}"
            res = json.loads(urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "RadarBot"}), timeout=8).read().decode("utf-8"))
            pod = res.get("data") or []
            if pod:
                c_eur = int(pod[0].get("price", 0))
                c_rsd = int(c_eur * 117)
                if c_rsd > 0:
                    d_url = "https://www." + "aviasales.com" + pod[0].get("link", f"/search/BEG{dest}1") + ("&" if "?" in pod[0].get("link", "") else "?") + "marker=509346"
                    st = [{"naziv": f"Avio karta BEG → {dest} ({datum}) — {c_eur} EUR", "prod": "Aviasales", "cena": c_rsd, "stara": 0, "pop": 20, "link": d_url, "aff": True, "rekord": True}]
                    return st, c_rsd
        except Exception:
            pass
        return [], 0
    if not os.path.exists(radar_baza.DB_PATH):
        radar_baza.osvezi_bazu()
    varijante = prosiri_pojmove(pojam)
    svi_redovi = {}
    for var in varijante:
        for red in radar_baza.pretrazi_bazu(var, limit=80):
            naziv, prod, cena, stara, pop, link = red
            if budzet and cena > budzet:
                continue
            kljuc = f"{prod}:{radar_baza.norm_tekst(naziv)[:45]}"
            if kljuc not in svi_redovi or cena < svi_redovi[kljuc][2]:
                svi_redovi[kljuc] = (naziv, prod, cena, stara, pop, link)

    kandidati = list(svi_redovi.values())
    if not kandidati:
        return [], 0

    cene = sorted(x[2] for x in kandidati)
    prosek_cene = sum(cene) / len(cene)

    aff_lista = []
    ostalo_lista = []
    for st in kandidati:
        naziv, prod, cena, stara, pop, link = st
        aff_url = _aff_link(link, prod)
        rekord = cena <= prosek_cene * 0.78 and len(cene) >= 4
        stavka = {
            "naziv": naziv, "prod": ime_radnje(prod, aff_url), "cena": cena,
            "stara": stara, "pop": pop, "link": aff_url,
            "aff": je_affiliate(aff_url, prod), "rekord": rekord
        }
        if stavka["aff"]:
            aff_lista.append(stavka)
        else:
            ostalo_lista.append(stavka)

    aff_lista.sort(key=lambda x: (-x["pop"], x["cena"]))
    ostalo_lista.sort(key=lambda x: (x["cena"], -x["pop"]))

    # Opšti uslov: provera top ponuda na ePonudi (max +4% od tržišnog minimuma)
    try:
        from radar import proveri_eponuda_cenu
        provereni = []
        for s in aff_lista[:14]:
            if len(provereni) >= 10:
                break
            if s["cena"] >= 2000:
                ok, _ = proveri_eponuda_cenu(s["naziv"], s["cena"], min_prag=2000)
                if not ok:
                    continue
            provereni.append(s)
        aff_izbor = provereni[:10]
    except Exception:
        aff_izbor = aff_lista[:10]

    # Odnos 70/30 (do 10 affiliate + do 5 tržišnih/market ponuda = do 15 ukupno)
    ostalo_izbor = ostalo_lista[:5]
    if len(aff_izbor) < 10:
        ostalo_izbor = ostalo_lista[: max_ukupno - len(aff_izbor)]
    elif len(ostalo_izbor) < 5:
        aff_izbor = aff_lista[: max_ukupno - len(ostalo_izbor)]

    finalno = aff_izbor + ostalo_izbor
    min_cena = min((x["cena"] for x in finalno), default=0)
    return finalno[:max_ukupno], min_cena

def formatiraj_dm_odgovor(pojam, budzet, ponude):
    budzet_txt = f" (budžet do <b>{budzet:,} RSD</b>)".replace(",", ".") if budzet else ""
    if not ponude:
        return (
            f"🔎 <b>Aktiviran lični radar za:</b> <i>{pojam}</i>{budzet_txt}\n\n"
            f"Trenutno u bazi (3.399+ artikala i marketa) nema aktivne ponude koja ispunjava sve uslove.\n"
            f"🛡️ <b>Stražarim narednih 7 dana</b> i javljam ti čim cena padne (napiši <b>stop</b> za prekid)."
        )

    linije = [f"🎯 <b>TOP {len(ponude)} NAJBOLJIH ULOVA ZA:</b> <i>{pojam}</i>{budzet_txt}\n"]
    for i, p in enumerate(ponude, 1):
        oznaka = "🏆 " if p["rekord"] else ("🔥 " if p["pop"] >= 30 else "• ")
        pop_txt = f" (<b>-{p['pop']}%</b>)" if p["pop"] >= 5 else ""
        cena_txt = f"<b>{p['cena']:,} RSD</b>".replace(",", ".")
        if p["link"]:
            linije.append(f"{i}. {oznaka}<a href=\"{p['link']}\">{p['naziv'][:58]}</a> — {cena_txt}{pop_txt} <i>[{p['prod']}]</i>")
        else:
            linije.append(f"{i}. {oznaka}{p['naziv'][:58]} — {cena_txt}{pop_txt} <i>[{p['prod']}]</i>")

    linije.append("\n🛡️ <i>Nastavljam da pratim narednih 7 dana i javljam čim padne još niža cena (napiši <b>stop</b> za prekid).</i>")
    return "\n".join(linije)

if __name__ == "__main__":
    p, b = parsiraj_upit("/prati patike ispod 8000din")
    rez, mc = nadji_70_30_ponude(p, b)
    print(f"[TEST LICNI RADAR] Pojam={p!r}, Budzet={b}, Pronadjeno={len(rez)}, Min={mc}")
