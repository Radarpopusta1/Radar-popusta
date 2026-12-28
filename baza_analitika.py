# -*- coding: utf-8 -*-
import os
import re
import time
import sqlite3
import datetime

DB_FAJL = "radar.db"
GLAVNE_SOBE = (2, 3, 4, 5, 6, 9)

def _conn():
    c = sqlite3.connect(DB_FAJL, timeout=15)
    c.execute("""CREATE TABLE IF NOT EXISTS rezerva_objava (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        soba_id INTEGER NOT NULL,
        kljuc_link TEXT UNIQUE,
        kljuc_naslov TEXT,
        tekst TEXT NOT NULL,
        link TEXT,
        slika TEXT,
        skor REAL DEFAULT 0,
        kreirano INTEGER NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS poslati_log (
        kljuc TEXT PRIMARY KEY,
        soba_id INTEGER,
        ts INTEGER NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS istorija_cena_30d (
        kljuc TEXT NOT NULL,
        cena REAL NOT NULL,
        ts INTEGER NOT NULL
    )""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_rez_soba ON rezerva_objava(soba_id, kreirano)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_ist_klj ON istorija_cena_30d(kljuc, ts)")
    return c

def ocisti_isteklo():
    sad = int(time.time())
    c = _conn()
    try:
        # Brise rezervu stariju od 12h (43200s), duplikate starije od 7d i cene starije od 30d
        c.execute("DELETE FROM rezerva_objava WHERE ? - kreirano > 43200", (sad,))
        c.execute("DELETE FROM poslati_log WHERE ? - ts > 604800", (sad,))
        c.execute("DELETE FROM istorija_cena_30d WHERE ? - ts > 2592000", (sad,))
        c.commit()
    finally:
        c.close()

def norm_kljuc_naslova(tekst):
    cist = re.sub(r"<[^>]+>", "", str(tekst or ""))
    prvi = cist.splitlines()[0] if cist else ""
    prvi = re.sub(r"^[^a-zA-Z0-9čćžšđČĆŽŠĐ]*-?\d+\s*%\s*\|\s*", "", prvi)
    prvi = re.sub(r"\b[A-Z]{1,3}\d{3,6}\b", "", prvi)
    return re.sub(r"[^a-z0-9čćžšđ]+", " ", prvi.lower()).strip()[:36]

def je_poslato_7d(link, tekst):
    sad = int(time.time())
    cl = str(link or "").split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)
    c = _conn()
    try:
        if cl:
            r = c.execute("SELECT 1 FROM poslati_log WHERE kljuc = ? AND ? - ts <= 604800", (f"l:{cl}", sad)).fetchone()
            if r:
                return True
        if len(cn) >= 10:
            r = c.execute("SELECT 1 FROM poslati_log WHERE kljuc = ? AND ? - ts <= 604800", (f"n:{cn}", sad)).fetchone()
            if r:
                return True
        return False
    finally:
        c.close()

def zabelezi_poslato(link, tekst, soba_id):
    sad = int(time.time())
    cl = str(link or "").split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)
    c = _conn()
    try:
        if cl:
            c.execute("INSERT OR REPLACE INTO poslati_log(kljuc, soba_id, ts) VALUES (?, ?, ?)", (f"l:{cl}", int(soba_id or 0), sad))
        if len(cn) >= 10:
            c.execute("INSERT OR REPLACE INTO poslati_log(kljuc, soba_id, ts) VALUES (?, ?, ?)", (f"n:{cn}", int(soba_id or 0), sad))
        c.execute("DELETE FROM rezerva_objava WHERE kljuc_link = ? OR kljuc_naslov = ?", (cl, cn))
        c.commit()
    finally:
        c.close()

def sacuvaj_u_rezervu_12h(soba_id, tekst, link, slika="", skor=0.0):
    sid = int(soba_id or 0)
    if sid not in GLAVNE_SOBE or not link or je_poslato_7d(link, tekst):
        return False
    cl = str(link).split("?")[0].rstrip("/")
    cn = norm_kljuc_naslova(tekst)
    sad = int(time.time())
    c = _conn()
    try:
        c.execute(
            "INSERT OR IGNORE INTO rezerva_objava(soba_id, kljuc_link, kljuc_naslov, tekst, link, slika, skor, kreirano) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, cl, cn, str(tekst), str(link), str(slika or ""), float(skor or 0), sad)
        )
        # Drzimo maksimalno 15 najboljih u rezervi po sobi
        c.execute(
            "DELETE FROM rezerva_objava WHERE soba_id = ? AND id NOT IN (SELECT id FROM rezerva_objava WHERE soba_id = ? ORDER BY skor DESC, kreirano DESC LIMIT 15)",
            (sid, sid)
        )
        c.commit()
        return True
    finally:
        c.close()

def uzmi_iz_rezerve_12h(soba_id):
    sid = int(soba_id or 0)
    sad = int(time.time())
    c = _conn()
    try:
        redovi = c.execute(
            "SELECT id, tekst, link, slika FROM rezerva_objava WHERE soba_id = ? AND ? - kreirano <= 43200 ORDER BY skor DESC, kreirano DESC LIMIT 5",
            (sid, sad)
        ).fetchall()
        for rid, txt, lnk, slk in redovi:
            c.execute("DELETE FROM rezerva_objava WHERE id = ?", (rid,))
            c.commit()
            if not je_poslato_7d(lnk, txt):
                return {"tekst": txt, "link": lnk, "slika": slk}
        return None
    finally:
        c.close()

def stanje_rezerve_po_sobi():
    sad = int(time.time())
    c = _conn()
    try:
        mapa = {s: 0 for s in GLAVNE_SOBE}
        for sid, cnt in c.execute("SELECT soba_id, COUNT(*) FROM rezerva_objava WHERE ? - kreirano <= 43200 GROUP BY soba_id", (sad,)).fetchall():
            if sid in mapa:
                mapa[sid] = int(cnt)
        return mapa
    finally:
        c.close()
