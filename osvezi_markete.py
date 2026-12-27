import csv, io, json, os, re, subprocess, urllib.parse, urllib.request

LANCI_MAPA = {
    "delhaize": "Maxi",
    "maxi": "Maxi",
    "mercator": "Idea / Roda",
    "idea": "Idea / Roda",
    "roda": "Idea / Roda",
    "lidl": "Lidl",
    "dis": "DIS",
    "univerexport": "Univerexport",
    "gomex": "Gomex",
    "aman": "Aman",
    "vero": "Super Vero",
    "metro": "Metro",
    "persu": "PerSu",
    "mikromarket": "Mikromarket",
    "yuhor": "Yuhor",
    "podunavlje": "Podunavlje",
    "luki": "Luki Komerc",
}

def _prepoznaj_lanac(tekst):
    t = str(tekst or "").lower()
    for kljuc, ime in LANCI_MAPA.items():
        if kljuc in t:
            return ime
    return ""

def _parsiraj_broj(val):
    s = re.sub(r"[^0-9.,]", "", str(val or "").strip())
    if not s:
        return 0
    try:
        if "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".")
        elif "," in s:
            s = s.replace(",", ".")
        return int(round(float(s)))
    except Exception:
        return 0

def preuzmi_sve_markete():
    s = chr(47)
    q = urllib.parse.quote("Ценовници")
    url = f"https:{s}{s}data.gov.rs{s}api{s}1{s}datasets{s}?q={q}&page_size=60"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    katalog = {}
    obradjeni_lanci = set()

    for ds in data.get("data", []):
        naslov_ds = ds.get("title", "")
        org = (ds.get("organization") or {}).get("name", "")
        resursi = [r for r in ds.get("resources", []) if str(r.get("format", "")).lower() in ("csv", "txt", "") and r.get("url")]
        if not resursi:
            continue
        zadnji = resursi[-1]
        lanac = _prepoznaj_lanac(f"{naslov_ds} {org} {zadnji.get('title', '')} {zadnji.get('url', '')}")
        if not lanac or lanac in obradjeni_lanci:
            continue

        csv_url = zadnji["url"]
        print(f"Preuzimam {lanac} ({zadnji.get('title', '')[:35]})...", flush=True)
        try:
            r_csv = urllib.request.urlopen(urllib.request.Request(csv_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25)
            sirovo = r_csv.read()
            tekst = ""
            for enc in ("utf-8-sig", "utf-8", "cp1250", "cp1251", "latin-1"):
                try:
                    tekst = sirovo.decode(enc)
                    break
                except Exception:
                    pass
            if not tekst:
                continue

            prvi_red = tekst.splitlines()[0] if tekst.splitlines() else ""
            sep = ";" if prvi_red.count(";") >= prvi_red.count(",") else ","
            reader = csv.DictReader(io.StringIO(tekst), delimiter=sep)
            if not reader.fieldnames:
                continue

            kolone = {k.lower().strip(): k for k in reader.fieldnames if k}
            k_naziv = next((v for k, v in kolone.items() if ("naziv proizvoda" in k or "naziv artikla" in k or "artikal" in k or k == "naziv" or k == "proizvod") and "kategorij" not in k and "trgovc" not in k), None)
            k_brend = next((v for k, v in kolone.items() if "robna marka" in k or "brend" in k or "proizvodjac" in k), None)
            k_cena = next((v for k, v in kolone.items() if any(w in k for w in ("maloprodajna", "redovna", "cena", "price")) and "akcij" not in k and "jedinic" not in k), None)
            k_akcija = next((v for k, v in kolone.items() if "akcij" in k or "sniz" in k or "promo" in k), None)
            if not k_naziv or not k_cena:
                continue

            br_lanca = 0
            for red in reader:
                naz = re.sub(r"\s+", " ", str(red.get(k_naziv) or "")).strip()
                if len(naz) < 4:
                    continue
                c_red = _parsiraj_broj(red.get(k_cena))
                c_akc = _parsiraj_broj(red.get(k_akcija)) if k_akcija else 0
                c_final = c_akc if (35 <= c_akc < c_red) else c_red
                if not (35 <= c_final <= 25000):
                    continue
                c_stara = c_red if c_red > c_final else c_final
                kljuc = f"{lanac}:{naz.lower()[:65]}"
                if kljuc not in katalog or c_final < katalog[kljuc]["c"]:
                    katalog[kljuc] = {"n": naz[:95], "c": c_final, "s": c_stara, "p": lanac}
                    br_lanca += 1
                    if br_lanca >= 15000:
                        break
            if br_lanca > 0:
                obradjeni_lanci.add(lanac)
                print(f"  -> {lanac}: ucitano {br_lanca} proizvoda!", flush=True)
        except Exception as e:
            print(f"  -> {lanac} preskocen: {e}", flush=True)

    lista = list(katalog.values())
    with open("marketi_katalog.json", "w", encoding="utf-8") as fp:
        json.dump(lista, fp, ensure_ascii=False, separators=(",", ":"))
    print(f"\n[GOTOVO] Sacuvano ukupno {len(lista)} artikala iz {len(obradjeni_lanci)} trgovinskih lanaca u marketi_katalog.json!")
    return len(lista)

if __name__ == "__main__":
    ukupno = preuzmi_sve_markete()
    if ukupno > 100:
        subprocess.run(['git', 'pull', '--rebase', '-X', 'theirs', 'origin', 'main'], check=False)
        subprocess.run(["git", "add", "marketi_katalog.json", "osvezi_markete.py"], check=False)
        subprocess.run(["git", "commit", "-m", f"Osvezen zvanicni katalog marketa ({ukupno} proizvoda sa data.gov.rs)"], check=False)
        subprocess.run(["git", "push", "origin", "main"], check=False)
