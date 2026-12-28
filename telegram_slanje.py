# -*- coding: utf-8 -*-
import os
import re
import json
import time
import datetime
import urllib.parse
import urllib.request
import soba_klasifikator

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"

GLAVNE_SOBE = (2, 3, 4, 5, 6, 9)
PREUSMERI_6_SOBA = {
    750: 3,        # Apoteka i suplementi -> Lepota, Parfemi & Apoteka (Soba 3)
    8: 2, 11: 2,   # Sport i obuca -> Moda, Obuca & Sport (Soba 2)
    12: 5,         # Ljubimci -> Marketi, Hrana & Hemija (Soba 5)
    10: 4,         # Igracke -> Bebe, Deca & Igracke (Soba 4)
    7: 9, 250: 9,  # Kuhinja i dom -> Kuca, Kuhinja & Mali aparati (Soba 9)
    274: 6, 271: 6, 1188: 6  # Auto i alati -> Tehnika, Auto & Alati (Soba 6)
}
DNEVNI_LIMIT_SOBA = {3: 10, 2: 9, 5: 9, 4: 7, 9: 7, 6: 6}

_SATNI_BROJAC = {}
_DNEVNI_GLOBALNI = {"datum": "", "broj": 0}
RENTGEN_STAT = {
    "primljeno": 0,
    "poslato": {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 9: 0, "general": 0},
    "odbijeno": {}
}

def _odbij(razlog):
    RENTGEN_STAT["odbijeno"][razlog] = RENTGEN_STAT["odbijeno"].get(razlog, 0) + 1
    return False

def _beograd_sada():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))

def resetuj_rentgen():
    RENTGEN_STAT["primljeno"] = 0
    RENTGEN_STAT["poslato"] = {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 9: 0, "general": 0}
    RENTGEN_STAT["odbijeno"] = {}

def ispisi_rentgen():
    print(
        f"=== RENTGEN TELEGRAM SLANJA === Primljeno: {RENTGEN_STAT['primljeno']} | "
        f"Poslato: {RENTGEN_STAT['poslato']} | Odbijeno: {RENTGEN_STAT['odbijeno']}",
        flush=True
    )

def posalji_telegram(tekst, soba_id=None, link=None, slika=None, nadji_sliku_fn=None, **kwargs):
    RENTGEN_STAT["primljeno"] += 1
    tekst = re.sub(r"(?:^|\s)#[A-Za-zČĆŽŠĐčćžšđ0-9_]+", "", str(tekst or "")).strip()
    tekst = re.sub(r"\n{3,}", "\n\n", tekst)
    txt_low = tekst.lower()
    lnk_low = str(link or "").lower()

    # 1. Zastita General sobe (samo Welcome objava prolazi)
    if soba_id in (None, 0, 1):
        if "dobrodošli u radar popusta" not in txt_low:
            return _odbij("general_zakljucan")
        soba_id = None
    else:
        soba_id = int(soba_id)
        if soba_id in PREUSMERI_6_SOBA:
            soba_id = PREUSMERI_6_SOBA[soba_id]

    # 2. Zabrana agregator i nevalidnih linkova
    if link and any(x in lnk_low for x in ("eponuda.com", "mastercard.rs", "najcesca-pitanja", "uslovi-koriscenja", "/#")):
        return _odbij("agregator_ili_los_link")

    # 3. Tihi nocni rezim (23:00 - 07:00 CET)
    sad_sr = _beograd_sada()
    if soba_id is not None and (sad_sr.hour >= 23 or sad_sr.hour < 7):
        return _odbij("tihi_nocni_rezim")

    # 4. Provera soba i pragova popusta za 6 glavnih soba
    if soba_id is not None:
        danas_str = sad_sr.strftime("%Y-%m-%d")
        if _DNEVNI_GLOBALNI["datum"] != danas_str:
            _DNEVNI_GLOBALNI["datum"] = danas_str
            _DNEVNI_GLOBALNI["broj"] = 0
        if _DNEVNI_GLOBALNI["broj"] >= 48:
            return _odbij("dnevni_globalni_limit_48")

        m_pop = re.search(r"-(\d{2,3})\s*%", txt_low)
        if m_pop:
            p_val = int(m_pop.group(1))
            max_doz = 83 if soba_id in (2, 3) else 76
            if p_val > max_doz:
                return _odbij("nerealni_popust")

        txt_cist = re.sub(r"<[^>]+>", "", tekst)
        nas_t = txt_cist.splitlines()[0][:120] if txt_cist else tekst[:120]
        nova_s, _ = soba_klasifikator.koriguj_sobu("", nas_t, soba_id, tekst[:80])
        if isinstance(nova_s, int) and nova_s in PREUSMERI_6_SOBA:
            nova_s = PREUSMERI_6_SOBA[nova_s]
        if nova_s in GLAVNE_SOBE:
            soba_id = nova_s

        if soba_id not in GLAVNE_SOBE:
            return _odbij("van_6_soba")

        sat_klj = f"{soba_id}_{int(time.time() // 3600)}"
        if _SATNI_BROJAC.get(sat_klj, 0) >= 2:
            return _odbij("satni_limit_sobe")

        # 7-dnevna zastita od duplikata po linku i naslovu
        pl_fajl = "poslati_linkovi.json"
        pl = set(json.load(open(pl_fajl, encoding="utf-8"))) if os.path.exists(pl_fajl) else set()
        orig_u = str(link or "")
        cist_l = orig_u.split("?")[0].rstrip("/") if orig_u else ""
        cist_n = re.sub(r"[^a-z0-9čćžšđ]+", " ", nas_t.lower()).strip()[:45]
        if (cist_l and cist_l in pl) or (len(cist_n) >= 10 and f"n:{cist_n}" in pl):
            return _odbij("duplikat_7d")

        # Dnevni limit po sobi
        baza_f = "prodavnice_cene.json"
        bz = json.load(open(baza_f, encoding="utf-8")) if os.path.exists(baza_f) else {}
        lim_klj = f"_dnevno_soba_{danas_str}"
        lim_mapa = bz.get(lim_klj, {})
        if lim_mapa.get(str(soba_id), 0) >= DNEVNI_LIMIT_SOBA.get(soba_id, 6):
            return _odbij("dnevni_limit_sobe")

        # Affiliate preusmeravanje preko Vercel /api/go
        if link and orig_u.startswith("http") and "/api/go?" not in orig_u:
            m_dom = re.search(r"https?://(?:www\.)?([^/]+)", orig_u)
            izvor = (m_dom.group(1).split(".")[0].capitalize()) if m_dom else "Grupa"
            link = "https://vercel.app" + urllib.parse.quote(izvor) + "&u=" + urllib.parse.quote(orig_u)

        # Upis potvrde pre slanja
        if cist_l:
            pl.add(cist_l)
        if len(cist_n) >= 10:
            pl.add(f"n:{cist_n}")
        json.dump(list(pl)[-6000:], open(pl_fajl, "w", encoding="utf-8"), ensure_ascii=False)
        lim_mapa[str(soba_id)] = lim_mapa.get(str(soba_id), 0) + 1
        bz[lim_klj] = lim_mapa
        json.dump(bz, open(baza_f, "w", encoding="utf-8"), ensure_ascii=False)
        _SATNI_BROJAC[sat_klj] = _SATNI_BROJAC.get(sat_klj, 0) + 1
        _DNEVNI_GLOBALNI["broj"] += 1

    if not TOKEN:
        return _odbij("nema_telegram_tokena_lokalno")

    time.sleep(2.5)
    domen = "api.telegram.org"
    slika = slika or (nadji_sliku_fn(link) if (link and callable(nadji_sliku_fn)) else "")
    if slika:
        try:
            req_img = urllib.request.Request(slika, headers={"User-Agent": "Mozilla/5.0", "Referer": link or slika})
            img_bytes = urllib.request.urlopen(req_img, timeout=10).read()
            if len(img_bytes) > 1500:
                bnd = "----RadarBoundary7MA4YWxkTrZu0gW"
                crlf = b"\r\n"
                polja = {"chat_id": str(CHAT_ID), "caption": tekst, "parse_mode": "HTML"}
                if soba_id:
                    polja["message_thread_id"] = str(soba_id)
                delovi = []
                for k, v in polja.items():
                    delovi.append(f"--{bnd}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
                delovi.append(f"--{bnd}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"slika.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode("utf-8") + img_bytes + crlf + f"--{bnd}--\r\n".encode("utf-8"))
                zahtev = urllib.request.Request(f"https://{domen}/bot{TOKEN}/sendPhoto", data=b"".join(delovi), headers={"Content-Type": f"multipart/form-data; boundary={bnd}"})
                with urllib.request.urlopen(zahtev, timeout=8) as odg:
                    res = json.loads(odg.read().decode("utf-8"))
                    RENTGEN_STAT["poslato"][soba_id or "general"] += 1
                    return res
        except Exception:
            pass

    parametri = {"chat_id": CHAT_ID, "text": tekst, "parse_mode": "HTML", "disable_web_page_preview": ("t.me/radarpopusta" in tekst)}
    if soba_id:
        parametri["message_thread_id"] = soba_id
    zahtev = urllib.request.Request(f"https://{domen}/bot{TOKEN}/sendMessage", data=urllib.parse.urlencode(parametri).encode("utf-8"))
    try:
        with urllib.request.urlopen(zahtev, timeout=8) as odg:
            res = json.loads(odg.read().decode("utf-8"))
            RENTGEN_STAT["poslato"][soba_id or "general"] += 1
            return res
    except Exception as e:
        print(f"Telegram slanje greska: {e}", flush=True)
        return _odbij("telegram_api_greska")
