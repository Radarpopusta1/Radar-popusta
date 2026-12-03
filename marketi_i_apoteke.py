import urllib.request, json, csv, io, zipfile, os
exec("\n".join(open("radar.py", encoding="utf-8").read().splitlines()[:180]))
BAZA = "marketi_poslato.json"
poslato = json.load(open(BAZA, encoding="utf-8")) if os.path.exists(BAZA) else []
LANCI = [("delhaize", "Maxi / Mega Maxi", 5, "#marketi"), ("mercator", "Idea / Roda", 5, "#marketi"), ("lidl", "Lidl Srbija", 5, "#marketi"), ("univerexport", "Univerexport", 5, "#marketi"), ("drogerie", "dm / Lilly Drogerie", 274, "#apoteke")]
def get_json(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read().decode("utf-8"))
def pokreni():
    ukupno = 0
    for upit, naziv_lanca, soba, tag in LANCI:
        if ukupno >= 2: break
        try:
            orgs = get_json(f"https://data.gov.rs/api/1/organizations/?q={urllib.request.quote(upit)}&page_size=2").get("data", [])
            if not orgs: continue
            org_id = orgs[0]["id"]
            ds = get_json(f"https://data.gov.rs/api/1/datasets/?organization={org_id}&page_size=3").get("data", [])
            resursi = [(r.get("last_modified", ""), r["url"]) for d in ds for r in d.get("resources", []) if r.get("url") and any(ext in r.get("url", "").lower() for ext in [".csv", ".zip", "/s/resources/"])]
            if not resursi: continue
            resursi.sort(reverse=True)
            fajl_url = resursi[0][1]
            raw = urllib.request.urlopen(urllib.request.Request(fajl_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read()
            if raw[:2] == b"PK":
                zf = zipfile.ZipFile(io.BytesIO(raw))
                csv_ime = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
                tekst = zf.read(csv_ime).decode("utf-8-sig", errors="ignore")
            else:
                tekst = raw.decode("utf-8-sig", errors="ignore")
            delim = ";" if tekst.count(";") > tekst.count(",") else ","
            reader = csv.DictReader(io.StringIO(tekst), delimiter=delim)
            akcije = []
            for row in reader:
                r_low = {str(k).lower().strip(): str(v).strip() for k, v in row.items() if k}
                ime = next((v for k, v in r_low.items() if "naziv" in k or "artik" in k or "proizvod" in k), "")
                cene = []
                for k, v in r_low.items():
                    if any(w in k for w in ["cena", "akcij", "redovn", "maloprod", "mpc"]):
                        try:
                            val = float(v.replace(".", "").replace(",", ".")) if "," in v else float(v)
                            if 40 <= val <= 50000: cene.append(val)
                        except: pass
                cene = sorted(set(cene))
                if ime and len(cene) >= 2 and cene[0] * 1.25 <= cene[-1] <= cene[0] * 3.0:
                    pop = round((1 - cene[0] / cene[-1]) * 100)
                    kljuc = f"{naziv_lanca}:{ime[:40]}:{int(cene[0])}"
                    if kljuc not in poslato:
                        akcije.append((pop, ime[:80], cene[-1], cene[0], kljuc))
            akcije.sort(reverse=True)
            for pop, ime, stara, nova, kljuc in akcije[:1]:
                msg = f"🛒 <b>AKCIJA ({naziv_lanca}) -{pop}%</b>\n\n📦 <b>{ime}</b>\n❌ Redovna cena: {stara:,.2f} RSD\n✅ Akcijska cena: <b>{nova:,.2f} RSD</b>\n📍 Zvanični cenovnik trgovca (data.gov.rs)\n{tag}"
                posalji_telegram(msg, soba_id=soba)
                poslato.append(kljuc)
                ukupno += 1
        except Exception as e: print(naziv_lanca, "info:", e)
    json.dump(poslato[-600:], open(BAZA, "w", encoding="utf-8"), ensure_ascii=False)
    print("MARKETI I APOTEKE POSLATO:", ukupno)
if __name__ == "__main__": pokreni()
