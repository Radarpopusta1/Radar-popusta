import re, urllib.request
from bs4 import BeautifulSoup

CENOTEKA_URLOVI = [
    "https://cenoteka.rs",
    "https://cenoteka.rs",
    "https://cenoteka.rs",
    "https://cenoteka.rs",
    "https://cenoteka.rs",
    "https://cenoteka.rs",
    "https://cenoteka.rs",
]

NAS_SPISAK_NAMIRNICA = (
    "kafa", "grand", "doncafe", "jacobs", "nescafe", "espresso", "caj",
    "ulje", "dijamant", "iskon", "vital", "maslinovo", "secer", "brasno", "testenina", "pirinac", "tunjevina",
    "mleko", "jogurt", "sir", "kackavalj", "feta", "maslac", "margarin", "pavlaka", "jaja",
    "meso", "piletina", "svinjetina", "junetina", "cevapi", "kobasica", "prsuta", "kulen", "sunka", "cajna",
    "cokolada", "milka", "plazma", "keks", "med", "nutella", "eurocrem",
    "sok", "nektar", "voda", "knjaz", "rosa", "pivo", "zajecarsko", "jelen", "lav", "heineken",
    "ariel", "persil", "merix", "fax", "duel", "lenor", "silan", "prasak", "kapsule", "omeksivac", "deterdzent",
    "finish", "fairy", "somat", "tablete za", "toalet papir", "perfex", "zewa", "ubrusi", "pelene", "pampers", "violeta",
    "sampon", "gel za tusiranje", "pasta za zube", "colgate", "nivea", "dove"
)

def pokupi_cenoteka_ponude():
    rezultati = []
    vidjeni = set()
    for url in CENOTEKA_URLOVI:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
            html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
            soup = BeautifulSoup(html, "html.parser")
            for a in soup.select("a[href*='/artikal/'], a[href*='/proizvod/'], .product-item, .article-box"):
                blok = a if a.name != "a" else (a.parent or a)
                tekst = re.sub(r"\s+", " ", blok.get_text(" ", strip=True))
                link_el = blok.find("a", href=True) if blok.name != "a" else a
                href = link_el["href"] if link_el else ""
                if href and not href.startswith("http"):
                    href = "https://cenoteka.rs" + href
                if not href or href in vidjeni:
                    continue
                cene = [float(c.replace(".", "").replace(",", ".")) for c in re.findall(r"(\d{2,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:RSD|din)", tekst, re.I)]
                cene = [c for c in cene if 150 <= c <= 25000]
                if len(cene) >= 2:
                    nova_c, stara_c = min(cene), max(cene)
                    popust = round(((stara_c - nova_c) / stara_c) * 100)
                    naziv = re.sub(r"\d+(?:\.\d+)?(?:,\d+)?\s*(?:RSD|din).*", "", tekst, flags=re.I).strip(" -|•")
                    nl = naziv.lower()
                    if len(naziv) >= 6 and 10 <= popust <= 75 and any(k in nl for k in NAS_SPISAK_NAMIRNICA):
                        vidjeni.add(href)
                        rezultati.append({
                            "naziv": naziv[:90],
                            "cena": nova_c,
                            "stara": stara_c,
                            "popust": popust,
                            "link": href,
                            "lanac": "Cenoteka (Najniža u marketima)"
                        })
        except Exception:
            continue
    return rezultati
