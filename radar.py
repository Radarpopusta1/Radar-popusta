  broj_snizenja = 0
  for link, info in novi_podaci.items():
    radnja = info["radnja"]
    naziv = info["naziv"]
    nova_cena = info["cena"]

    if link in stara_baza:
      stara_cena = stara_baza[link]["cena"]
      if nova_cena < stara_cena:
        popust = round(((stara_cena - nova_cena) / stara_cena) * 100, 1)
        if popust >= MIN_POPUST:
          broj_snizenja += 1
          ikonica = "🧴" if radnja == "Jasmin" else "👟"
          poruka = (
              f"🔥 <b>PAD CENE ({radnja})! -{popust}%</b>\n\n"
              f"{ikonica} <b>{naziv}</b>\n"
              f"❌ Stara cena: {stara_cena:,.2f} RSD\n"
              f"✅ Nova cena: <b>{nova_cena:,.2f} RSD</b>\n\n"
              f'🔗 <a href="{link}">Pogledaj u prodavnici</a>'
          )
          posalji_telegram(poruka)

    stara_baza[link] = {"radnja": radnja, "naziv": naziv, "cena": nova_cena}

  with open(BAZA_FAJL, "w", encoding="utf-8") as f:
    json.dump(stara_baza, f, ensure_ascii=False, indent=2)

  print(f"GOTOVO! Ukupno u bazi: {len(stara_baza)} | Poslato: {broj_snizenja}")


pokreni_radar()
