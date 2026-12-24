# -*- coding: utf-8 -*-
from soba_klasifikator import odredi_sobu as _odredi, je_validan_naziv_za_objavu

def odredi_sobu(naziv: str, kategorija: str = "", radnja: str = "", url: str = ""):
    return _odredi(naziv, kategorija, radnja, url), ""
