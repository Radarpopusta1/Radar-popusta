def brzi_skidac(u, fn):
    h=fn(u) or ""
    if len(h)<500:
        try:
            req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
            h=urllib.request.urlopen(req,timeout=12).read().decode("utf-8","ignore")
        except Exception: pass
    return h

import os, re, json, urllib.request
def pokreni_dodatke(TOKEN, posalji_telegram, skini_stranicu, novi_podaci):
    try: novi_podaci=json.load(open("prodavnice_cene.json",encoding="utf-8"))
    except Exception: novi_podaci={}
    try:
        zelje=json.load(open("zelje.json",encoding="utf-8")) if os.path.exists("zelje.json") else {}
        res=json.loads(urllib.request.urlopen(f"telegram.org{TOKEN}/getUpdates?timeout=1",timeout=10).read().decode("utf-8"))
        for u in res.get("result",[]):
            msg=u.get("message") or u.get("channel_post") or {}
            tekst=str(msg.get("text","")).strip()
            if tekst.lower().startswith("/prati "):
                tr=tekst[7:].strip().lower(); kor=msg.get("from",{}); ime=kor.get("username") or kor.get("first_name","Kupac")
                zelje[tr]={"user":ime,"thread":msg.get("message_thread_id"),"poslato":[]}
                posalji_telegram(f"DODATO U RADAR: Pratimo za vas {tr} u svim prodavnicama!",soba_id=msg.get("message_thread_id"))
        for tr,pod in list(zelje.items()):
            for link,info in novi_podaci.items():
                if tr in info.get("naziv","").lower() and link not in pod.get("poslato",[]):
                    ut="@"+pod["user"] if not pod["user"].startswith("@") else pod["user"]
                    r=info.get("radnja",""); n=info.get("naziv",""); c=int(info.get("cena",0))
                    posalji_telegram(f"PRONADJENO ZA {ut}! - {r} - {n} - Cena: {c:,} RSD - {link}",soba_id=pod.get("thread"),link=link)
                    pod.setdefault("poslato",[]).append(link)
        json.dump(zelje,open("zelje.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def proveri_kataloge(posalji_telegram, skini_stranicu):
    try:
        pk=json.load(open("poslati_katalozi.json",encoding="utf-8")) if os.path.exists("poslati_katalozi.json") else []
        h=brzi_skidac("katalozi.rs") or ""
        mk=["lidl","maxi","idea","roda","dis","univerexport","gomex","aman","metro"]
        for lnk,mt in re.findall(r'<a[^>]+href="(https://katalozi[.]rs/[^"]+)"[^>]>(.?)',h,re.S):
            if any(m in lnk.lower() for m in mk) and lnk not in pk and "<img" in mt:
                nz=re.sub(r'<[^>]+>'," ",mt).strip()[:90]; pk.append(lnk)
                posalji_telegram(f"NOVI KATALOG AKCIJA U MARKETU! - {nz} - {lnk}",soba_id=5,link=lnk)
                if len(pk)>25: break
        json.dump(pk,open("poslati_katalozi.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def proveri_putovanja(posalji_telegram, skini_stranicu):
    try:
        pp=json.load(open("poslata_putovanja.json",encoding="utf-8")) if os.path.exists("poslata_putovanja.json") else []
        for a in ['travelland.rs', 'argus.rs', 'filiptravel.rs', 'kontiki.rs', 'odeonworldtravel.rs', 'bigblue.rs', 'ponte.rs', 'sabra.rs', 'vivatravel.rs', 'fibula.rs', 'barcinotours.rs', 'planatours.rs', 'euroturs.rs', 'supernovatravel.rs', 'olympic.rs']:
            h=brzi_skidac("https://www."+a+"/last-minute",skini_stranicu) or ""
            for hr,tx in re.findall(r'<a[^>]+href="([^"]+)"[^>]>(.?)',h,re.S):
                cs=re.sub(r'<[^>]+>'," ",tx).strip()
                m=re.search(r'(\d{2,3})\s*(EUR|eur|€)',cs)
                if m and len(cs)>15:
                    pl=hr if hr.startswith("http") else "https://www."+a+("/" if not hr.startswith("/") else "")+hr
                    if pl not in pp:
                        pp.append(pl); posalji_telegram(f"LAST MINUTE PUTOVANJE ({a}) - {cs[:110]} - Cena od: {m.group(1)} EUR - {pl}",soba_id=8,link=pl)
                        if len(pp)>15: break
        json.dump(pp,open("poslata_putovanja.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
    except Exception: pass

def nadji_sliku_uni(link, skini_stranicu):
    try:
        h=brzi_skidac(link,skini_stranicu) or ""
        d="/".join(link.split("/")[:3])
        ps=[r'property="og:image"[^>]+content="([^"]+)"',r'content="([^"]+)"[^>]+property="og:image"',r'name="twitter:image"[^>]+content="([^"]+)"',r'"image"\s*:\s*"([^"]+)"',r'<img[^>]+(?:src|data-src|data-lazy|data-original)="([^"]+(?:[.]jpg|[.]jpeg|[.]png|[.]webp))"']
        for p in ps:
            m=re.search(p,h,re.I)
            if m:
                u=m.group(1).replace("\/","/").strip()
                if not any(x in u.lower() for x in ["logo","icon","banner"]):
                    if u.startswith("//"): return "https:"+u
                    if u.startswith("/"): return d+u
                    if u.startswith("http"): return u
    except Exception: pass
    return ""

def nadji_cenu_uni(h):
    for p in [r'"price"\s*:\s*"?(\d+[.,]?\d*)',r'price:amount"[^>]+content="([\d.,]+)"',r'itemprop="price"[^>]+content="([\d.,]+)"',r'data-price="([\d.,]+)"',r'(\d{1,3}(?:[.]\d{3})+)\s*(?:RSD|din|DIN)']:
        m=re.search(p,h,re.I)
        if m:
            try:
                v=float(m.group(1).replace(".","").replace(",","."))
                if 100<=v<=5000000: return v
            except Exception: pass
    return 0
