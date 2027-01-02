# -*- coding: utf-8 -*-
import os
import re
import json
import time
import datetime
import urllib.parse
import urllib.request
import soba_klasifikator, naucni_motor
import baza_analitika

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = "-1005933881365"

GLAVNE_SOBE = (2, 3, 4, 5, 6, 7, 8, 9, 250, 271, 274, 1188)
PREUSMERI_6_SOBA = {
    750: 274, 11: 2, 10: 7, 12: 5, 1257: 8
}
DNEVNI_LIMIT_SOBA = {2: 6, 3: 6, 4: 5, 5: 6, 6: 6, 7: 5, 8: 5, 9: 6, 250: 6, 271: 5, 274: 5, 1188: 5}

_SATNI_BROJAC = {}
_DNEVNI_GLOBALNI = {"datum": "", "broj": 0}
RENTGEN_STAT = {
    "primljeno": 0,
    "poslato": {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 250: 0, 271: 0, 274: 0, 1188: 0, "general": 0},
    "dopunjeno_iz_rezerve": {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 250: 0, 271: 0, 274: 0, 1188: 0},
    "odbijeno": {}
}

def _odbij(razlog):
    RENTGEN_STAT["odbijeno"][razlog] = RENTGEN_STAT["odbijeno"].get(razlog, 0) + 1
    return False

def _beograd_sada():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))

def ispisi_rentgen():
    rez_mapa = baza_analitika.stanje_rezerve_po_sobi()
    print(
        f"=== RENTGEN TELEGRAM SLANJA === Primljeno: {RENTGEN_STAT['primljeno']} | "
        f"Poslato: {RENTGEN_STAT['poslato']} | Dopunjeno rez.12h: {RENTGEN_STAT['dopunjeno_iz_rezerve']} | "
        f"Rezerva 12h spremno: {rez_mapa} | Odbijeno: {RENTGEN_STAT['odbijeno']}",
        flush=True
    )

def posalji_telegram(tekst, soba_id=None, link=None, slika=None, nadji_sliku_fn=None, **kwargs):
    tekst = re.sub(r"\bpopust samo preuzimanje\s*", "", str(tekst or ""), flags=re.IGNORECASE)
    tekst = re.sub(r"\.(?:html|htm|php)\b", "", tekst, flags=re.IGNORECASE)
    m_c = re.search(r"Akcijska cena:\s*<b>([0-9\.]+)\s*RSD", tekst)
    if m_c:
        try:
            _c_num = float(m_c.group(1).replace(".", ""))
            _prvi_red = tekst.splitlines()[0]
            _jc = naucni_motor.izvuci_jedinicnu_cenu(re.sub(r"<[^>]+>", "", _prvi_red), _c_num)
            if _jc:
                tekst = tekst.replace(f"{m_c.group(1)} RSD</b>", f"{m_c.group(1)} RSD</b> ({_jc[2]})", 1)
            m_s = re.search(r"(?:Redovna|Stara) cena:\s*<s>([0-9\.]+)\s*RSD</s>", tekst)
            if m_s and "Ušteda:" not in tekst:
                _s_num = float(m_s.group(1).replace(".", ""))
                _ust = int(round(_s_num - _c_num))
                if _ust > 0:
                    _ust_f = f"{_ust:,}".replace(",", ".")
                    tekst = tekst.replace(f"{m_s.group(1)} RSD</s>", f"{m_s.group(1)} RSD</s>\n💰 Ušteda: <b>{_ust_f} RSD</b>", 1)
        except Exception:
            pass
    if slika and str(slika).startswith("http"):
        if any(b in str(slika).lower() for b in ("logo", "placeholder", "no-image", "no_image", "noimage", "default-product")):
            return _odbij("genericka_logo_slika")
        _sl_klj = f"img:{str(slika).strip().lower()}"
        try:
            _pl_s = json.load(open("poslati_linkovi.json", encoding="utf-8")) if os.path.exists("poslati_linkovi.json") else {}
            if isinstance(_pl_s, dict) and (time.time() - float(_pl_s.get(_sl_klj, 0) or 0)) < 7 * 86400:
                return _odbij("dupla_slika_7d")
        except Exception:
            pass
    RENTGEN_STAT["primljeno"] += 1
    baza_analitika.ocisti_isteklo()
    tekst = re.sub(r"(?:^|\s)#[A-Za-zČĆŽŠĐčćžšđ0-9_]+", "", str(tekst or "")).strip()
    tekst = re.sub(r"\n{3,}", "\n\n", tekst)
    txt_low = tekst.lower()
    lnk_low = str(link or "").lower()

    if soba_id in (None, 0, 1):
        if "dobrodošli u radar popusta" not in txt_low:
            return _odbij("general_zakljucan")
        soba_id = None
    else:
        soba_id = int(soba_id)
        if soba_id in PREUSMERI_6_SOBA:
            soba_id = PREUSMERI_6_SOBA[soba_id]

    if link and any(x in lnk_low for x in ("eponuda.com", "mastercard.rs", "najcesca-pitanja", "uslovi-koriscenja", "/search", "?q=", "pretrazi", "/#")):
        return _odbij("agregator_ili_los_link")

    sad_sr = _beograd_sada()
    if soba_id is not None and (sad_sr.hour >= 22 or sad_sr.hour < 6):
        if soba_id in GLAVNE_SOBE and link:
            baza_analitika.sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika or "")
        return _odbij("tihi_nocni_rezim_sacuvano_u_rez")

    if soba_id is not None:
        danas_str = sad_sr.strftime("%Y-%m-%d")
        if _DNEVNI_GLOBALNI["datum"] != danas_str:
            _DNEVNI_GLOBALNI["datum"] = danas_str
            _DNEVNI_GLOBALNI["broj"] = 0
        if _DNEVNI_GLOBALNI["broj"] >= 48:
            baza_analitika.sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika or "")
            return _odbij("dnevni_globalni_limit_48")

        m_pop = re.search(r"-(\d{2,3})\s*%", txt_low)
        p_val = int(m_pop.group(1)) if m_pop else 0
        if p_val > (83 if soba_id in (2, 3) else 76):
            return _odbij("nerealni_popust")

        txt_cist = re.sub(r"<[^>]+>", "", tekst)
        nas_t = txt_cist.splitlines()[0][:120] if txt_cist else tekst[:120]
        nova_s, _ = soba_klasifikator.koriguj_sobu("", nas_t, soba_id, tekst[:80])
        if isinstance(nova_s, int) and nova_s in PREUSMERI_6_SOBA:
            nova_s = PREUSMERI_6_SOBA[nova_s]
        if nova_s in GLAVNE_SOBE:
            soba_id = nova_s

        if soba_id in PREUSMERI_6_SOBA:
            soba_id = PREUSMERI_6_SOBA[soba_id]
        if soba_id not in GLAVNE_SOBE:
            return _odbij("van_6_soba")

        cist_naslov = re.sub(r"^[^a-zA-Z0-9čćžšđČĆŽŠĐ]*-?\d+\s*%\s*\|\s*", "", nas_t).strip()
        if not soba_klasifikator.je_validan_naziv_za_objavu(cist_naslov):
            return _odbij("los_naslov_smece")
        if soba_klasifikator.je_token_duplikat(nas_t) or baza_analitika.je_poslato_7d(link, tekst):
            return _odbij("duplikat_7d")

        sat_klj = f"{soba_id}_{int(time.time() // 3600)}"
        je_aff = any(d in str(link or "").lower() for d in ("shoppster", "gymbeam", "tirendo", "a_aid="))
        if _SATNI_BROJAC.get(sat_klj, 0) >= (3 if je_aff else 1):
            baza_analitika.sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika or "", skor=p_val)
            return _odbij("satni_limit_sacuvano_u_rez12h")

        baza_f = "prodavnice_cene.json"
        bz = json.load(open(baza_f, encoding="utf-8")) if os.path.exists(baza_f) else {}
        lim_klj = f"_dnevno_soba_{danas_str}"
        lim_mapa = bz.get(lim_klj, {})
        if lim_mapa.get(str(soba_id), 0) >= DNEVNI_LIMIT_SOBA.get(soba_id, 6):
            baza_analitika.sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika or "", skor=p_val)
            return _odbij("dnevni_limit_sacuvano_u_rez12h")

        orig_u = str(link or "")
        if link and orig_u.startswith("http") and "/api/go?" not in orig_u:
            m_dom = re.search(r"https?://(?:www\.)?([^/]+)", orig_u)
            izvor = (m_dom.group(1).split(".")[0].capitalize()) if m_dom else "Grupa"
            link = "https://radar-popusta." + "vercel.app/api/go?s=" + urllib.parse.quote(izvor) + "&u=" + urllib.parse.quote(orig_u)
            tekst = re.sub(r"href='[^']*'", f"href='{link}'", tekst)

        baza_analitika.zabelezi_poslato(orig_u, tekst, soba_id)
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
    if soba_id is not None and soba_id not in (5, 8, 271) and not slika:
        return _odbij("nema_slike_proizvoda")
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

def dopuni_prazne_sobe_iz_rezerve(nadji_sliku_fn=None):
    for sid in GLAVNE_SOBE:
        if RENTGEN_STAT["poslato"].get(sid, 0) == 0:
            stavka = baza_analitika.uzmi_iz_rezerve_12h(sid)
            if stavka:
                if posalji_telegram(stavka["tekst"], soba_id=sid, link=stavka["link"], slika=stavka.get("slika"), nadji_sliku_fn=nadji_sliku_fn):
                    RENTGEN_STAT["dopunjeno_iz_rezerve"][sid] += 1
