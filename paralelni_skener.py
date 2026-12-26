import io, json, os, re, sqlite3, time, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
import radar_baza

REGISTAR_PATH = "prodavnice_registar.json"

def ucitaj_ili_kreiraj_registar():
    radnje = []
    if os.path.exists(REGISTAR_PATH):
        try:
            radnje = json.load(open(REGISTAR_PATH, encoding="utf-8"))
        except Exception:
            radnje = []
    postojeci_url = {r.get("url", "").strip() for r in radnje}

    if os.path.exists("feed_urlovi.txt"):
        for linija in open("feed_urlovi.txt", encoding="utf-8"):
            linija = linija.strip()
            if not linija or linija.startswith("#") or "|" not in linija:
                continue
            ime, url = [x.strip() for x in linija.split("|", 1)]
            if url and url not in postojeci_url:
                radnje.append({"ime": ime, "url": url, "aktivna": True, "affiliate": True})
                postojeci_url.add(url)

    with open(REGISTAR_PATH, "w", encoding="utf-8") as f:
        json.dump(radnje, f, ensure_ascii=False, indent=2)
    return [r for r in radnje if r.get("aktivna", True) and r.get("url")]

def _parsiraj_broj(txt):
    if not txt:
        return 0
    s = re.sub(r"[^\d.,]", "", str(txt))
    if not s:
        return 0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        delovi = s.split(",")
        s = s.replace(",", "") if len(delovi[-1]) == 3 else s.replace(",", ".")
    try:
        return int(round(float(s)))
    except Exception:
        return 0

def skini_i_parsiraj_radnju(radnja):
    ime = radnja.get("ime", "Web Shop")
    url = radnja.get("url", "")
    rezultati = []
    try:
        try:
            from curl_cffi import requests as _c_ps
            raw = _c_ps.get(url, impersonate="chrome", timeout=12).content
        except Exception:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=12).read()
        for _, elem in ET.iterparse(io.BytesIO(raw), events=("end",)):
            tag = elem.tag.split("}")[-1].lower()
            if tag in ("item", "product", "offer", "entry"):
                pod = {}
                for child in elem:
                    ctag = child.tag.split("}")[-1].lower()
                    if child.text and child.text.strip():
                        pod[ctag] = child.text.strip()
                naziv = pod.get("title") or pod.get("name") or pod.get("product_name") or ""
                link = pod.get("link") or pod.get("url") or pod.get("product_url") or ""
                cena = _parsiraj_broj(pod.get("sale_price") or pod.get("price_vat") or pod.get("price") or pod.get("cena"))
                stara = _parsiraj_broj(pod.get("old_price") or pod.get("regular_price") or pod.get("price") or cena)
                if stara < cena:
                    stara = cena
                if naziv and link.startswith("http") and cena > 50:
                    pop = round((1 - cena / stara) * 100) if stara > cena else 0
                    rezultati.append((link[:240], naziv[:120], radar_baza.norm_tekst(naziv), ime[:40], cena, stara, pop, link))
                elem.clear()
    except Exception:
        pass
    return ime, rezultati

def pokreni_paralelni_skener(max_radnika=20):
    radnje = ucitaj_ili_kreiraj_registar()
    if not radnje:
        return 0
    sada = int(time.time())
    conn = radar_baza.init_db()
    c = conn.cursor()
    ukupno = 0
    with ThreadPoolExecutor(max_workers=max_radnika) as pool:
        buduci = [pool.submit(skini_i_parsiraj_radnju, r) for r in radnje]
        for fut in as_completed(buduci):
            _, stavke = fut.result()
            if stavke:
                c.executemany("""INSERT INTO proizvodi (kljuc, naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link, azurirano)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(kljuc) DO UPDATE SET cena=excluded.cena, stara_cena=excluded.stara_cena, popust=excluded.popust, azurirano=excluded.azurirano""",
                    [s + (sada,) for s in stavke])
                ukupno += len(stavke)
    conn.commit()
    conn.close()
    print(f"[PARALELNI SKENER v2] Radnji={len(radnje)}, Uvezeno artikala u radar.db={ukupno}")
    return ukupno

if __name__ == "__main__":
    pokreni_paralelni_skener()
