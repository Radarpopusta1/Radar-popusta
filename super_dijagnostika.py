import ast, glob, json, os, re

print("=========================================")
print("   SUPER DIJAGNOSTIKA - RADAR POPUSTA    ")
print("=========================================")

greske = 0

print("\n[1] PROVERA SINTAKSE SVIH PYTHON FAJLOVA:")
for f in sorted(glob.glob("*.py")):
    src = open(f, encoding="utf-8").read()
    try:
        ast.parse(src, filename=f)
        print(f"  OK  -> {f} ({len(src.splitlines())} linija)")
    except SyntaxError as e:
        print(f"  ERR -> {f} linija {e.lineno}: {e.msg}")
        greske += 1

print("\n[2] PROVERA JSON BAZA PODATAKA:")
for jf in ("prodavnice_cene.json", "dognet_poslato.json"):
    if os.path.exists(jf):
        try:
            data = json.load(open(jf, encoding="utf-8"))
            print(f"  OK  -> {jf} ({len(data)} kljuceva)")
        except Exception as e:
            print(f"  ERR -> {jf} ostecen: {e}")
            greske += 1
    else:
        print(f"  INFO-> {jf} ne postoji lokalno")

print("\n[3] PROVERA KLJUCNIH PRAVILA I TAJMINGA:")
r = open("radar.py", encoding="utf-8").read()
d = open("drzavni_cenovnici.py", encoding="utf-8").read()
dod = open("dodaci.py", encoding="utf-8").read()
m = open("marketi_i_apoteke.py", encoding="utf-8").read()

pravila = [
    ("Telegram link preview iskljucen", "disable_web_page_preview" in r),
    ("Tehnomanija (11h) i Gigatron (17h)", "_tm_11_" in r and "_gg_17_" in r),
    ("Link sobe Tehnika (6/704)", "6/704" in r),
    ("dm drogerie markt aktivan (11h i 19h)", "dm drogerie markt" in d and "(10, 11, 18, 19)" in d),
    ("Link sobe Parfemi/drogerija (750)", "750" in d),
    ("Katalog ponedeljkom i cetvrtkom (09h)", "(0, 3)" in d and "8 <= _sad_bg.hour <= 10" in d),
    ("Android Chrome zastita", "Android preskace Chrome" in r),
    ("XML promenljiva naslov cista", "name 'naziv'" not in m and "naslov = izvuci_tag" in m),
    ("f-string linija 183 ociscen", "+ tag" in d),
]

for naziv, ok in pravila:
    print(f"  {'OK ' if ok else 'ERR'} -> {naziv}")
    if not ok:
        greske += 1

print("\n=========================================")
if greske == 0:
    print(" REZULTAT: SVE JE 100% CISTO I SPREMNO! ")
else:
    print(f" REZULTAT: PRONADJENO {greske} PROBLEMA! ")
print("=========================================")
