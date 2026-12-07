import json, datetime, collections, urllib.parse, re, glob

AFFILIATE_WHITELIST = {
    "shoppster.rs": "Shoppster (XML Affiliate)",
    "gymbeam.rs": "GymBeam (XML Affiliate)",
    "emmezeta.rs": "Emmezeta (Dognet Affiliate)",
    "tirendo.rs": "Tirendo (XML Affiliate)",
    "autogume.rs": "Autogume (XML Affiliate)",
    "aviasales.tpo.lu": "Aviasales (Travelpayouts)",
    "yesim.tpo.lu": "Yesim eSIM (Travelpayouts)",
    "https://travelpayouts.com": "Travelpayouts API"
}

SOCIJALNI_PROGRAM = [
    "Drzavni cenovnici (Maxi, Idea, Roda, Dis, Lidl, Univerexport)",
    "dm drogerie markt (2x dnevno: 11h i 19h)"
]

def generisi_izvestaj():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d %H:%M")
    domeni = collections.Counter()
    ukupno_zapisa = 0

    for jf in glob.glob("*.json"):
        if jf == "telemetrija_izvora.json": continue
        try:
            data = json.load(open(jf, encoding="utf-8"))
            if isinstance(data, dict):
                for k in data:
                    if str(k).startswith("_"): continue
                    ukupno_zapisa += 1
                    if str(k).startswith("http"):
                        d = urllib.parse.urlparse(str(k)).netloc.replace("www.", "")
                        if d: domeni[d] += 1
        except Exception:
            pass

    svi_fajlovi = [f for f in glob.glob("*.py") if f != "telemetrija.py"]
    kod = "\n".join(open(f, encoding="utf-8").read() for f in svi_fajlovi if glob.glob(f))
    svi_dom = re.findall(r"https?://([a-zA-Z0-9.-]+)", kod)
    preskoci = ("t.me", "telegram.org", "jina.ai", "google", "github", "w3.org", "mozilla.org", "data.gov.rs")
    konfigurisani = sorted({d.replace("www.", "") for d in svi_dom if "." in d and not any(x in d for x in preskoci)})

    aff_status = {}
    for dom, naziv in AFFILIATE_WHITELIST.items():
        prisutan = dom in kod or any(dom in d for d in konfigurisani)
        aff_status[naziv] = {"status": "AKTIVAN_ZASTICEN" if prisutan else "NIJE_U_KODU", "url_zapisa_u_bazi": domeni.get(dom, 0)}

    aktivni_web = {d: domeni[d] for d in konfigurisani if domeni[d] > 0 and d not in AFFILIATE_WHITELIST}
    ostali_web = [d for d in konfigurisani if domeni[d] == 0 and d not in AFFILIATE_WHITELIST]

    izvestaj = {
        "poslednje_azuriranje": now,
        "ukupno_zapisa_u_svim_bazama": ukupno_zapisa,
        "1_AFFILIATE_PARTNERI_ZASTICENI": aff_status,
        "2_SOCIJALNI_PROGRAM": SOCIJALNI_PROGRAM,
        "3_AKTIVNE_WEB_PRODAVNICE_SA_ZAPISIMA": dict(sorted(aktivni_web.items(), key=lambda x: -x[1])),
        "4_OSTALI_KONFIGURISANI_DOMENI": ostali_web
    }

    try:
        import glob as _g
        prati_zelje = []
        for fn in _g.glob("*prati*.json") + _g.glob("*zelje*.json") + _g.glob("*watch*.json"):
            pod = json.load(open(fn, encoding="utf-8"))
            if isinstance(pod, dict):
                for _k, _v in pod.items():
                    if isinstance(_v, list):
                        for item in _v:
                            pojam = item.get("pojam") or item.get("query") or (item if isinstance(item, str) else "")
                            if pojam: prati_zelje.append(str(pojam).lower().strip())
                    elif isinstance(_v, str):
                        prati_zelje.append(_v.lower().strip())
            elif isinstance(pod, list):
                for item in pod:
                    pojam = item.get("pojam") or item.get("query") or (item if isinstance(item, str) else "")
                    if pojam: prati_zelje.append(str(pojam).lower().strip())
        from collections import Counter
        izvestaj["najtrazenije_prati"] = dict(Counter(prati_zelje).most_common(30))
    except Exception:
        izvestaj["najtrazenije_prati"] = {}

    json.dump(izvestaj, open("telemetrija_izvora.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[TELEMETRIJA PRO] Affiliate: {len(aff_status)} | Aktivni web: {len(aktivni_web)} | Ukupno zapisa: {ukupno_zapisa}")

if __name__ == "__main__":
    generisi_izvestaj()
