# -*- coding: utf-8 -*-
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from curl_cffi import requests as cffi_req
except Exception:
    cffi_req = None

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

def preuzmi_jedan_url(url, timeout=12):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "sr-RS,sr;q=0.9,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=timeout) as odg:
            html = odg.read().decode("utf-8", errors="ignore")
            if len(html) > 500:
                return {"url": url, "ok": True, "html": html, "ms": int((time.time() - t0) * 1000)}
    except Exception:
        pass
    if cffi_req is not None:
        try:
            r = cffi_req.get(url, impersonate="chrome", timeout=timeout)
            if r.status_code == 200 and len(r.text) > 500:
                return {"url": url, "ok": True, "html": r.text, "ms": int((time.time() - t0) * 1000)}
        except Exception as e:
            return {"url": url, "ok": False, "html": "", "greska": str(e)[:60], "ms": int((time.time() - t0) * 1000)}
    return {"url": url, "ok": False, "html": "", "greska": "blocked_or_empty", "ms": int((time.time() - t0) * 1000)}

def preuzmi_paralelno(lista_urlova, max_radnika=10, timeout=12):
    t_start = time.time()
    jedinstveni = list(dict.fromkeys([u for u in lista_urlova if isinstance(u, str) and u.startswith("http")]))
    rezultati = {}
    ok_br = 0
    with ThreadPoolExecutor(max_workers=max_radnika) as pool:
        buduci = {pool.submit(preuzmi_jedan_url, u, timeout): u for u in jedinstveni}
        for f in as_completed(buduci):
            r = f.result()
            rezultati[r["url"]] = r
            if r["ok"]:
                ok_br += 1
    trajanje = round(time.time() - t_start, 2)
    print(f"=== RENTGEN PARALELNOG SKENERA === URL-ova: {len(jedinstveni)} | Uspesno: {ok_br} | Vreme: {trajanje}s", flush=True)
    return rezultati
