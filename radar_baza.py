import json, os, re, sqlite3, time

DB_PATH = "radar.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS proizvodi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kljuc TEXT UNIQUE,
        naziv TEXT,
        naziv_norm TEXT,
        prodavnica TEXT,
        cena INTEGER,
        stara_cena INTEGER,
        popust INTEGER,
        link TEXT,
        azurirano INTEGER
    )""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_naziv_norm ON proizvodi(naziv_norm)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_popust ON proizvodi(popust DESC)")
    conn.commit()
    return conn

def norm_tekst(t):
    t = str(t).lower()
    for a, b in (("č","c"),("ć","c"),("ž","z"),("š","s"),("đ","dj")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()

def osvezi_bazu():
    conn = init_db()
    c = conn.cursor()
    sada = int(time.time())
    uneto = 0

    if os.path.exists("prodavnice_cene.json"):
        try:
            with open("prodavnice_cene.json", encoding="utf-8") as f:
                podaci = json.load(f)
            if isinstance(podaci, dict):
                for link, info in podaci.items():
                    if not isinstance(info, dict):
                        continue
                    naziv = str(info.get("naziv") or info.get("title") or "").strip()
                    cena = int(float(info.get("cena") or info.get("price") or 0))
                    stara = int(float(info.get("stara") or info.get("old_price") or cena))
                    prod = str(info.get("prodavnica") or info.get("radnja") or info.get("store") or "Web Shop").strip()
                    if naziv and cena > 30:
                        pop = round((1 - cena / stara) * 100) if stara > cena else 0
                        c.execute("""INSERT INTO proizvodi (kljuc, naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link, azurirano)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ON CONFLICT(kljuc) DO UPDATE SET cena=excluded.cena, stara_cena=excluded.stara_cena, popust=excluded.popust, azurirano=excluded.azurirano""",
                            (link[:240], naziv[:120], norm_tekst(naziv), prod[:40], cena, stara, pop, link, sada))
                        uneto += 1
        except Exception:
            pass

    if os.path.exists("marketi_danas.json"):
        try:
            with open("marketi_danas.json", encoding="utf-8") as f:
                mark = json.load(f)
            for m in mark:
                naziv = str(m.get("naziv", "")).strip()
                cena = int(m.get("cena", 0))
                stara = int(m.get("stara", cena))
                lanac = str(m.get("lanac", "Market")).strip()
                link = str(m.get("link", ""))
                if naziv and cena > 30:
                    kljuc = f"market:{lanac}:{norm_tekst(naziv)[:60]}"
                    pop = int(m.get("popust", 0))
                    c.execute("""INSERT INTO proizvodi (kljuc, naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link, azurirano)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(kljuc) DO UPDATE SET cena=excluded.cena, stara_cena=excluded.stara_cena, popust=excluded.popust, azurirano=excluded.azurirano""",
                        (kljuc, naziv[:120], norm_tekst(naziv), lanac[:40], cena, stara, pop, link, sada))
                    uneto += 1
        except Exception:
            pass

    conn.commit()
    conn.close()

    try:
        conn2 = init_db()
        c2 = conn2.cursor()
        c2.execute("SELECT naziv, naziv_norm, prodavnica, cena, stara_cena, popust, link FROM proizvodi ORDER BY popust DESC, cena ASC")
        redovi = [{"n": r[0], "nn": r[1], "p": r[2], "c": r[3], "s": r[4], "d": r[5], "l": r[6]} for r in c2.fetchall()]
        conn2.close()
        with open("radar_indeks.json", "w", encoding="utf-8") as f:
            json.dump(redovi, f, ensure_ascii=False)
    except Exception:
        pass

    print(f"[BAZA v2] Osvezeno stavki u radar.db: {uneto}")
    return uneto

def pretrazi_bazu(upit, limit=5):
    if not os.path.exists(DB_PATH):
        osvezi_bazu()
    reci = [w for w in norm_tekst(upit).split() if len(w) >= 2]
    if not reci:
        return []
    conn = init_db()
    c = conn.cursor()
    uslovi = " AND ".join(["naziv_norm LIKE ?" for _ in reci])
    parametri = [f"%{w}%" for w in reci] + [limit]
    c.execute(f"""SELECT naziv, prodavnica, cena, stara_cena, popust, link
                  FROM proizvodi WHERE {uslovi}
                  ORDER BY popust DESC, cena ASC LIMIT ?""", parametri)
    rez = c.fetchall()
    conn.close()
    return rez

if __name__ == "__main__":
    osvezi_bazu()
