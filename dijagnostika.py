import ast, json, os, subprocess

print("====================================================")
print("   RADAR POPUSTA - KOMPLETNA DIJAGNOSTIKA SISTEMA   ")
print("====================================================\n")

print("1. PROVERA SINTAKSE PYTHON FAJLOVA:")
for fn in ["radar.py", "marketi_i_apoteke.py", "dodaci.py"]:
    if os.path.exists(fn):
        try:
            ast.parse(open(fn, encoding="utf-8").read())
            print(f"  [OK] {fn} -> 100% ispravan")
        except Exception as e:
            print(f"  [GRESKA] {fn} -> {e}")

m = open("marketi_i_apoteke.py", encoding="utf-8").read()
r = open("radar.py", encoding="utf-8").read()

print("\n2. PROVERA MARKETINGA, PSIHOLOGIJE I ZASTITA:")
pravila = [
    ("Tihi nocni rezim (23:00-07:00h) u radar.py", "TIHI NOCNI REZIM" in r),
    ("Tvrdi limit 20 objava po krugu", "ukupno >= 20" in m),
    ("Nocna zastita u XML slanju", "_h_sr >= 23 or _h_sr < 7" in m),
    ("Pametni Deal Scoring algoritam", "def deal_score(" in m),
    ("Srpski bestseler brendovi i hitovi", "SR_HITOVI =" in m and "BRENDOVI =" in m),
    ("Psiholoski pragovi po sobama (PRAGOVI)", "PRAGOVI =" in m),
    ("Ravnomerna raspodela prodavnica (2 prolaza)", "_prolaz in (1, 2)" in m),
    ("Soba 242 (zelje.json) u XML pretrazi", "zelje.json" in m),
    ("Trajna istorija (_xml_poslato)", "_xml_poslato" in m),
    ("Bezbedno raspakivanje PLAYWRIGHT_SAJTOVI", "len(_x) > 3" in r),
    ("Citanje zaglavlja radar.py [:190]", "[:190]" in m),
]
for naziv, ok in pravila:
    print(f"  [{'OK' if ok else 'FALI'}] {naziv}")

print("\n3. MAPA SVIH 12 TELEGRAM SOBA:")
sobe = [
    (2, "Patike / sport"), (3, "Parfemi / drogerija"), (4, "Bebe / deca"),
    (5, "Hrana / marketi"), (6, "Tehnika / bela tehnika"), (7, "Igracke / gejming"),
    (8, "Putovanja / avio karte"), (9, "Odeca / moda"), (242, "Prati proizvod"),
    (250, "Kuca / namestaj / alati"), (271, "Autodelovi / gume"), (274, "Apoteke / zdravlje")
]
for sid, ime in sobe:
    ok = (str(sid) in m or str(sid) in r)
    print(f"  Soba {sid:>3} ({ime:<23}): {'[OK]' if ok else '[PROVERI]'}")

print("\n4. STATUS PRODAVNICA I XML FEED-OVA:")
if os.path.exists("feed_urlovi.txt"):
    for l in open("feed_urlovi.txt", encoding="utf-8"):
        if l.strip():
            p = l.strip().split("|")
            ime, url, sid = p[0], p[1], (p[2] if len(p) > 2 else "?")
            try:
                out = subprocess.check_output(["curl", "-s", "-L", "-A", "Mozilla/5.0", "--max-time", "8", url]).decode("utf-8", errors="ignore")[:120]
                status = "AKTIVAN XML" if ("<item" in out.lower() or "<product" in out.lower() or "<?xml" in out.lower()) else "CEKA ODOBRENJE / BLOKIRAN"
            except Exception:
                status = "NEDOSTUPAN"
            print(f"  {ime:<15} | soba {sid:<4} | {status}")

if os.path.exists("prodavnice_cene.json"):
    pc = json.load(open("prodavnice_cene.json", encoding="utf-8"))
    print(f"\n5. MEMORIJA BAZE: sacuvano {len(pc.get('_xml_poslato', []))} poslatih XML objava.")
print("\n====================================================")
