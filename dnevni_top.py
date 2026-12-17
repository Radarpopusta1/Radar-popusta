import datetime, json, os

def izvuci_top_ulove(limit_po_grupi=6):
    if not os.path.exists("radar_indeks.json"):
        return [], []
    stavke = json.load(open("radar_indeks.json", encoding="utf-8"))
    kandidati, vidjeno = [], set()
    for it in stavke:
        c, d = int(it.get("c", 0)), int(it.get("d", 0))
        if c < 400 or not (15 <= d <= 85):
            continue
        klj = f"{it.get('p','')}:{it.get('nn','')[:40]}"
        if klj in vidjeno:
            continue
        vidjeno.add(klj)
        usteda = int(round(c * d / max(1, 100 - d)))
        kandidati.append({"n": it.get("n", ""), "p": it.get("p", "Web Shop"), "c": c, "d": d, "u": usteda, "l": it.get("l", "")})

    po_procentu = sorted(kandidati, key=lambda x: (-x["d"], x["c"]))[:limit_po_grupi]
    uzeti = {x["n"] for x in po_procentu}
    po_ustedi = [x for x in sorted(kandidati, key=lambda x: (-x["u"], -x["d"])) if x["n"] not in uzeti][:limit_po_grupi]
    return po_procentu, po_ustedi

def sastavi_top_poruku():
    po_proc, po_ust = izvuci_top_ulove(6)
    if not (po_proc or po_ust):
        return ""
    lin = ["🏆 <b>TOP ULOVI DANA — NAJVEĆE UŠTEDE U SRBIJI</b>\n"]
    if po_proc:
        lin.append("🔥 <b>NAJVEĆI PROCENTI SNIŽENJA (%):</b>")
        for i, x in enumerate(po_proc, 1):
            ct = f"<b>{x['c']:,} RSD</b>".replace(",", ".")
            lin.append(f"{i}. <a href=\"{x['l']}\">{x['n'][:50]}</a> — {ct} (<b>-{x['d']}%</b>) <i>[{x['p']}]</i>")
    if po_ust:
        lin.append("\n💰 <b>NAJVEĆA UŠTEDA U NOVCU (RSD):</b>")
        for i, x in enumerate(po_ust, 1):
            ct = f"<b>{x['c']:,} RSD</b>".replace(",", ".")
            ut = f"<b>-{x['u']:,} RSD</b>".replace(",", ".")
            lin.append(f"{i}. <a href=\"{x['l']}\">{x['n'][:50]}</a> — {ct} (ušteda {ut}) <i>[{x['p']}]</i>")
    lin.append("\n🤖 <i>Tražiš konkretan proizvod? Pošalji <code>/prati proizvod</code> u @radar_cena_srbija_2026_bot za Top 15 ponuda u 1s + 7 dana praćenja!</i>")
    return "\n".join(lin)

def proveri_i_posalji_general(posalji_fn):
    sad_srb = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    if sad_srb.hour != 18:
        return False
    danas = sad_srb.date().isoformat()
    baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
    if baza.get("_general_top_dan") == danas:
        return False
    msg = sastavi_top_poruku()
    if not msg:
        return False
    if posalji_fn(msg, soba_id=None):
        baza["_general_top_dan"] = danas
        json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        return True
    return False
