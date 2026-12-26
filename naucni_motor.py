import math, random, re, statistics

def izvuci_jedinicnu_cenu(naziv, cena):
    n = str(naziv or "").lower()
    c = float(cena or 0)
    if c <= 0:
        return None
    m_kom = re.search(r"\b(\d{1,3})\s*(?:kom|komada|pelena|kapsula|tableta|tab|pcs)\b", n)
    if m_kom:
        k = int(m_kom.group(1))
        if 5 <= k <= 300:
            return (round(c / k, 1), "kom", f"{round(c / k, 1):g} RSD/kom".replace(".", ","))
    m_kg = re.search(r"\b(\d+(?:[.,]\d+)?)\s*kg\b", n)
    if m_kg:
        kg = float(m_kg.group(1).replace(",", "."))
        if 0.1 <= kg <= 50:
            j = int(round(c / kg))
            return (j, "kg", f"{j:,} RSD/kg".replace(",", "."))
    m_g = re.search(r"\b(\d{2,4})\s*(?:g|gr)\b", n)
    if m_g:
        g = float(m_g.group(1))
        if 50 <= g <= 5000:
            j = int(round(c / (g / 1000.0)))
            return (j, "kg", f"{j:,} RSD/kg".replace(",", "."))
    m_l = re.search(r"\b(\d+(?:[.,]\d+)?)\s*(?:l|lit)\b", n)
    if m_l:
        lit = float(m_l.group(1).replace(",", "."))
        if 0.1 <= lit <= 30:
            j = int(round(c / lit))
            return (j, "l", f"{j:,} RSD/l".replace(",", "."))
    m_ml = re.search(r"\b(\d{2,4})\s*ml\b", n)
    if m_ml:
        ml = float(m_ml.group(1))
        if 100 <= ml <= 5000:
            j = int(round(c / (ml / 1000.0)))
            return (j, "l", f"{j:,} RSD/l".replace(",", "."))
    return None

def robustni_z_skor(trenutna_cena, istorija_cena):
    c = float(trenutna_cena or 0)
    ist = [float(x) for x in (istorija_cena or []) if x and float(x) > 0]
    if c <= 0 or len(ist) < 3:
        return 0.0
    med = statistics.median(ist)
    mad = statistics.median([abs(x - med) for x in ist])
    if mad <= 0:
        return round((c - med) / max(med * 0.05, 1.0), 2)
    return round(0.6745 * (c - med) / mad, 2)

def kanonski_id_proizvoda(naziv, ean=""):
    cist_ean = re.sub(r"\D", "", str(ean or ""))
    if 8 <= len(cist_ean) <= 14:
        return f"EAN:{cist_ean}"
    m_sku = re.search(r"\b([A-Z]{1,4}\d{2,6}(?:-[A-Z0-9]{1,5})?)\b", str(naziv or "").upper())
    if m_sku and len(m_sku.group(1)) >= 5 and not re.match(r"^(?:SPF|UV|LED|USB|HD)\d+$", m_sku.group(1)):
        return f"SKU:{m_sku.group(1)}"
    reci = [w for w in re.sub(r"[^a-z0-9čćžšđ]+", " ", str(naziv or "").lower()).split() if len(w) >= 3]
    return "TXT:" + "-".join(sorted(set(reci[:5]))) if reci else ""

def thompson_uzorak_sobe(klikovi, objave):
    alpha = max(1, int(klikovi or 0) + 1)
    beta = max(1, int(objave or 0) - int(klikovi or 0) + 2)
    return round(random.betavariate(alpha, beta), 4)
