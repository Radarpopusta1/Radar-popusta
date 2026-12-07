import json, datetime, collections, urllib.parse, re

def generisi_izvestaj():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d %H:%M")
    try:
        baza = json.load(open("prodavnice_cene.json", encoding="utf-8"))
    except Exception:
        baza = {}

    domeni = collections.Counter()
    ostali = 0
    for k in baza:
        if k.startswith("_"): continue
        if k.startswith("http"):
            try:
                d = urllib.parse.urlparse(k).netloc.replace("www.", "")
                if d: domeni[d] += 1
            except Exception:
                pass
        else:
            ostali += 1

    r = open("radar.py", encoding="utf-8").read()
    dod = open("dodaci.py", encoding="utf-8").read()
    svi_dom = re.findall(r"https?://([a-zA-Z0-9.-]+)", r + "\n" + dod)
    preskoci = ("t.me", "telegram.org", "jina.ai", "google", "github", "w3.org", "mozilla.org")
    konfigurisani = sorted({d.replace("www.", "") for d in svi_dom if "." in d and not any(x in d for x in preskoci)})

    aktivni = {d: domeni[d] for d in konfigurisani if domeni[d] > 0}
    bez_zapisa_u_bazi = [d for d in konfigurisani if domeni[d] == 0]

    izvestaj = {
        "poslednje_azuriranje": now,
        "ukupno_konfigurisanih_domena": len(konfigurisani),
        "aktivni_sa_zapisima": dict(sorted(aktivni.items(), key=lambda x: -x[1])),
        "bez_url_zapisa_u_bazi": bez_zapisa_u_bazi,
        "xml_i_ostali_zapisi": ostali
    }
    json.dump(izvestaj, open("telemetrija_izvora.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[TELEMETRIJA] Aktivnih domena: {len(aktivni)}/{len(konfigurisani)} | XML/ostali zapisi: {ostali}")

if __name__ == "__main__":
    generisi_izvestaj()
