# -*- coding: utf-8 -*-
import re
from soba_klasifikator import odredi_sobu as _odredi, je_validan_naziv_za_objavu

BRENDOVI = (
    "nike", "adidas", "new balance", "under armour", "puma", "reebok", "asics",
    "salomon", "north face", "ellesse", "champion", "samsung", "apple", "iphone",
    "ipad", "xiaomi", "lenovo", "asus", "hp", "dell", "lg", "sony", "bosch",
    "gorenje", "beko", "makita", "einhell", "dewalt", "lavazza", "ronnefeldt",
    "bivits", "collistar", "eucerin", "vichy", "bioderma", "cerave", "gymbeam",
    "versace", "hugo boss", "dior", "chanel", "karl lagerfeld", "pampers"
)

SR_HITOVI = (
    "patike", "jakna", "trenerka", "duks", "televizor", "laptop", "telefon",
    "ves masina", "frizider", "usisivac", "parfem", "kafa", "protein", "kreatin",
    "pelene", "burgija", "busilica", "testera", "glodalica", "auto guma", "akumulator"
)

def parsiraj_cenu(val) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if not val:
        return 0.0
    s = re.sub(r"[^\d.,]", "", str(val)).strip()
    if not s:
        return 0.0
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        delovi = s.split(",")
        if len(delovi[-1]) == 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        delovi = s.split(".")
        if len(delovi[-1]) == 3:
            s = s.replace(".", "")
    try:
        return float(s)
    except Exception:
        return 0.0

def odredi_sobu(naziv: str, kategorija: str = "", radnja: str = "", url: str = ""):
    return _odredi(naziv, kategorija, radnja, url), ""
