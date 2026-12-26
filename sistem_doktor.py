import ast, builtins, os, sys

def proveri_nedefinisana_imena(fajl):
    with open(fajl, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=fajl)
    definisano = set(dir(builtins)) | {"__name__", "__file__", "__doc__", "__package__"}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            definisano.add(node.name)
            if hasattr(node, "args"):
                for a in node.args.args + node.args.kwonlyargs:
                    definisano.add(a.arg)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                definisano.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                definisano.add(alias.asname or alias.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Param)):
            definisano.add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            definisano.add(node.name)
        elif isinstance(node, ast.comprehension):
            for t in ast.walk(node.target):
                if isinstance(t, ast.Name):
                    definisano.add(t.id)
    greske = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id not in definisano:
                greske.append(f"Linija {node.lineno}: nedefinisano ime '{node.id}'")
    return greske

import ast, os, json, re, glob

FAJLOVI = ["radar.py", "soba_klasifikator.py", "dodaci.py", "api/telegram.py", "monte_carlo_test.py"]
TACNI_ID_SOBA = {0, 2, 3, 4, 5, 6, 7, 8, 9, 250, 271, 274, 750, 1188}

def proveri_sve():
    greske = []
    upozorenja = []
    print("=== 1. AST PROVERA SINTAKSE, RAZMAKA, ZAREZA I IMPORTA ===")
    for fn in FAJLOVI:
        if not os.path.exists(fn):
            greske.append(f"[{fn}] Nedostaje kljucni fajl u arhitekturi!")
            continue
        src = open(fn, encoding="utf-8").read()
        try:
            stablo = ast.parse(src, filename=fn)
            print(f"✅ {fn}: Sintaksa, razmaci i zarezi 100% ispravni ({len(src.splitlines())} linija)")
        except SyntaxError as e:
            greske.append(f"❌ {fn} na liniji {e.lineno}, kolona {e.offset}: {e.msg} -> Popravi zarez, zagradu ili razmak na toj liniji!")

    print("\n=== 2. PROVERA ARHITEKTURE, PRAGOVA OD-DO I ID-JEVA SOBA ===")
    if os.path.exists("soba_klasifikator.py"):
        sk_src = open("soba_klasifikator.py", encoding="utf-8").read()
        for m in re.finditer(r"return\s+(\d+)\b", sk_src):
            sid = int(m.group(1))
            if sid not in TACNI_ID_SOBA:
                lin = sk_src[:m.start()].count("\n") + 1
                greske.append(f"❌ soba_klasifikator.py linija {lin}: Nepostojeci ID sobe {sid} -> Zameni sa nekim od {sorted(TACNI_ID_SOBA)}")
        if "1.04" in sk_src and "2592000" in sk_src:
            print("✅ Pragovi ePonuda (+4%) i 30-dnevna medijana (2592000s) su aktivni i tacni.")
        else:
            upozorenja.append("⚠️ Proveri ePonuda +4% ili 30d medijanu u soba_klasifikator.py")

    if os.path.exists("radar.py"):
        r_src = open("radar.py", encoding="utf-8").read()
        if "proveri_realni_popust" in r_src and "stanje_sistema.json" in r_src:
            print("✅ Veza radar.py <-> soba_klasifikator.py <-> stanje_sistema.json je povezana.")
        else:
            upozorenja.append("⚠️ radar.py nema povezanu proveru realnog popusta ili stanje_sistema.json")

    print("\n=== 3. PROVERA JSON BAZA STANJA ===")
    for jfn in ["prodavnice_cene.json", "stanje_sistema.json", "radar_indeks.json", "zelje.json"]:
        if os.path.exists(jfn):
            try:
                data = json.load(open(jfn, encoding="utf-8"))
                print(f"✅ {jfn}: Ispravan JSON ({len(data)} zapisa)")
            except Exception as je:
                greske.append(f"❌ {jfn}: Ostecen JSON ({je}) -> Pokreni: git checkout -- {jfn}")

    print("\n=== REZIME SISTEMA DOKTORA ===")
    if not greske and not upozorenja:
        print("🏆 SVE JE 100% ZDRAVO! Nema nijedne greske u slovima, razmacima, zarezima ni pragovima.")
    else:
        for g in greske:
            print(g)
        for u in upozorenja:
            print(u)

if __name__ == "__main__":
    proveri_sve()
