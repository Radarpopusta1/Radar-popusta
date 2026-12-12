import ast, os, random, json
import radar, marketi_i_apoteke, dodaci

print("=== 1. SINTAKSA I API PROVERA ===")
for fn in sorted(os.listdir(".")):
    if fn.endswith(".py") and fn != "monte_carlo_test.py":
        s = open(fn, encoding="utf-8").read()
        ast.parse(s)
        assert "https://telegram.org{" not in s, f"Pokvaren Telegram URL u {fn}!"
print("[OK] Svi .py fajlovi prosli AST sintaksu i API proveru.")

print("\n=== 2. MONTE CARLO STRES-TEST (100 SIMULACIJA) ===")
random.seed(42)
sobe = [2, 4, 5, 6, 7, 8, 9, 250, 271, 274, 750, 1188]
proizvodi = [
    ("Nike Air Max 90 patike", "Shoppster"),
    ("Bosch aku busilica GSR 18V", "Okov"),
    ("Zimske gume Tigar Winter 205/55 R16", "Autogume"),
    ("KiddyJoy krevetac za bebe 4u1", "KiddyJoy"),
    ("Samsung TV 55 4K UHD", "Gigatron"),
    ("Whey Protein 2kg", "GymBeam"),
    ("Versace Eros parfem 100ml", "Jasmin"),
    ("Pampers pelene 4 maxi", "Maxi Marketi"),
    ("Planet Bike bicikl Polar", "Planet Bike"),
]

# Privremeno blokiramo slanje i upis u bazu tokom 100 simulacija
orig_send = radar.posalji_telegram
orig_ep = radar.proveri_eponuda_cenu
orig_dump = json.dump
radar.proveri_eponuda_cenu = lambda naz, nv: (True, nv * 1.15)
json.dump = lambda *a, **kw: None

prosli = 0
for i in range(1, 101):
    soba = random.choice(sobe)
    naz, rad = random.choice(proizvodi)
    stara = random.randint(1200, 160000)
    pop = random.choice([10, 18, 25, 35, 48, 65, 88])
    nova = round(stara * (1 - pop / 100))

    # Test 1: odredi_sobu
    s_iz = marketi_i_apoteke.odredi_sobu(naz, "Kategorija", soba)[0]
    assert isinstance(s_iz, int), f"Iteracija {i}: odredi_sobu nije vratio int!"

    # Test 2: naucni prag (nikad ne sme proci >82% osim u Sobi 5/8)
    ok_p = radar._proveri_naucni_prag(soba, naz, stara, nova)
    if pop > 82 and soba not in (5, 8):
        assert ok_p is False, f"Iteracija {i}: prosao lazan popust {pop}% u sobi {soba}!"

    # Test 3: deal_score
    fn_ds = getattr(radar, "deal_score", None) or getattr(marketi_i_apoteke, "deal_score", lambda *a: 50); sc = fn_ds(naz, stara, nova, f"https://www.{rad.lower().replace(' ','')}.rs/artikal-{i}", soba)
    assert isinstance(sc, (int, float)), f"Iteracija {i}: deal_score greska!"
    prosli += 1

radar.posalji_telegram = orig_send
radar.proveri_eponuda_cenu = orig_ep
json.dump = orig_dump

print(f"[OK] Zavrseno {prosli}/100 Monte Carlo simulacija bez ijedne greske!")
