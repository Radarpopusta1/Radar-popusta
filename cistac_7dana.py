import json, os, time, urllib.parse, urllib.request

IZUZETE_SOBE = {1, "1"}  # General / Prati / Trazi ostaju netaknute

def zabelezi_poruku(odg_json, soba_id=None):
    try:
        if not isinstance(odg_json, dict) or not odg_json.get("ok"):
            return
        if soba_id in IZUZETE_SOBE:
            return
        mid = odg_json.get("result", {}).get("message_id")
        if not mid:
            return
        baza = json.load(open("prodavnice_cene.json", encoding="utf-8")) if os.path.exists("prodavnice_cene.json") else {}
        lista = baza.get("_poruke_7dana", [])
        lista.append({"mid": int(mid), "ts": int(time.time()), "soba": soba_id})
        baza["_poruke_7dana"] = lista[-8000:]
        json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass

def ocisti_starije_od_7_dana(token, chat_id):
    if not token or not chat_id or not os.path.exists("prodavnice_cene.json"):
        return
    try:
        baza = json.load(open("prodavnice_cene.json", encoding="utf-8"))
        lista = baza.get("_poruke_7dana", [])
        if not lista:
            return
        sad = int(time.time())
        granica = 7 * 86400  # 7 dana (168 sati)
        ostaju = []
        obrisano = 0
        for item in lista:
            ts = int(item.get("ts", sad))
            mid = item.get("mid")
            if not mid:
                continue
            if sad - ts >= granica:
                try:
                    url = f"https://api.telegram.org/bot{token}/deleteMessage"
                    data = urllib.parse.urlencode({"chat_id": chat_id, "message_id": mid}).encode("utf-8")
                    req = urllib.request.Request(url, data=data)
                    urllib.request.urlopen(req, timeout=8)
                    obrisano += 1
                    time.sleep(0.15)
                except Exception:
                    pass
            else:
                ostaju.append(item)
        baza["_poruke_7dana"] = ostaju
        json.dump(baza, open("prodavnice_cene.json", "w", encoding="utf-8"), ensure_ascii=False)
        if obrisano:
            print(f"[CISTAC 7 DANA] Uklonjeno {obrisano} isteklih ponuda starijih od 7 dana.", flush=True)
    except Exception as e:
        print("[CISTAC 7 DANA] info:", e, flush=True)
