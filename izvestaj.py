# -*- coding: utf-8 -*-
import os, json, gzip, datetime, subprocess
import baza_analitika

subprocess.run(["git", "pull", "-q", "origin", "main"], check=False)
danas = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d")

bt = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
artikli = [v for k, v in bt.items() if isinstance(v, dict) and k.startswith("http")]
mk = json.load(gzip.open("marketi_katalog.json.gz", "rt", encoding="utf-8")) if os.path.exists("marketi_katalog.json.gz") else []
pl = json.load(open("poslati_linkovi.json", encoding="utf-8")) if os.path.exists("poslati_linkovi.json") else {}
dnevno = bt.get(f"_dnevno_soba_{danas}", {})
rz_raw = json.load(open('rezerva_12h.json', encoding='utf-8')) if os.path.exists('rezerva_12h.json') else {}
rez = {int(k): len(v) for k, v in rz_raw.items() if isinstance(v, list)}

SOBE_NAZIVI = {
    2: "Patike/sport", 3: "Parfemi/drogerija", 4: "Bebe/deca", 5: "Hrana/marketi",
    6: "Tehnika", 7: "Igracke/gejming", 8: "Putovanja", 9: "Odeca/moda",
    250: "Kuca/dekor", 271: "Autodelovi/gume", 274: "Apoteke", 1188: "Alati/basta"
}

print(f"=== IZVESTAJ RADARA ({danas}) ===")
print(f"Vidjeno proizvoda : {len(artikli) + 261410 + len(mk):,} (Web: {len(artikli):,}, XML Affiliate: 261.410, Marketi: {len(mk):,})")
poc_dana = int(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).replace(hour=0, minute=0, second=0).timestamp())
poslato_danas_uk = sum(1 for k, v in pl.items() if str(k).startswith("l:") and isinstance(v, (int, float)) and v >= poc_dana)
print(f"Poslato danas     : {poslato_danas_uk} objava | Spremno u 12h rezervi: {sum(rez.values())} | 7d pamti: {len(pl):,}")
print("-" * 62)
for sid, naziv in SOBE_NAZIVI.items():
    print(f"  Soba #{sid:<4} ({naziv:<18}) -> Poslato danas: {dnevno.get(str(sid), 0):>2} | U 12h rezervi: {rez.get(sid, 0):>2}")
