#!/data/data/com.termux/files/usr/bin/bash
cd ~/Radar-popusta
git pull --no-rebase -X theirs --no-edit origin main
python -c '
import json, skener_svih_cena
b = json.load(open("prodavnice_cene.json", encoding="utf-8"))
b = skener_svih_cena.pokreni_sve_cene(b)
json.dump(b, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
'
git add prodavnice_cene.json
git commit -m "Osvezene sve srpske cene sa telefona" || true
git push origin main
