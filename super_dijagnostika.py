import ast, glob, json

print("=== SUPERDIJAGNOSTIKA RADAR POPUSTA ===")
greske = 0
for f in sorted(glob.glob("*.py")):
    if f == "super_dijagnostika.py": continue
    try:
        ast.parse(open(f, encoding="utf-8").read(), filename=f)
        print("OK sintaksa:", f)
    except Exception as e:
        print("GRESKA sintaksa:", f, e)
        greske += 1

try:
    zaglavlje = open("radar.py", encoding="utf-8").read().split("\ndef ")[0]
    ast.parse(zaglavlje)
    print("OK zaglavlje radar.py za marketi_i_apoteke.py")
except Exception as e:
    print("GRESKA zaglavlje:", e)
    greske += 1

try:
    b = json.load(open("prodavnice_cene.json", encoding="utf-8"))
    print(f"OK baza prodavnice_cene.json ({len(b)} stavki)")
except Exception as e:
    print("GRESKA baza:", e)
    greske += 1

print("REZULTAT:", "SVE SPREMNO ZA GITHUB 100%!" if greske == 0 else f"IMA {greske} GRESAKA!")
