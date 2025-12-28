from pymongo import MongoClient

# MongoDB bağlantısı
client = MongoClient("mongodb://localhost:27017/")
db = client["lojistik"]
ambar_koleksiyonu = db["ambar"]


def ambar_guncelle():
    print("\n=== AMBAR (YÜK) GÜNCELLEME ===")
    mal_adi = input("Güncellenecek malın adı: ")

    yuk = ambar_koleksiyonu.find_one({"mal_adi": mal_adi})

    if not yuk:
        print("❌ Bu isimde bir yük bulunamadı!")
        return

    print("\n📌 Mevcut Yük Bilgileri:")
    for key, val in yuk.items():
        if key != "_id":
            print(f"{key}: {val}")

    print("\n⚙ Boş bırakırsan eski bilgi korunur.")

    yeni_mal_adi = input(f"Mal Adı ({yuk['mal_adi']}): ") or yuk["mal_adi"]
    yeni_mal_cinsi = input(f"Mal Cinsi ({yuk['mal_cinsi']}): ") or yuk["mal_cinsi"]

    yeni_agirlik = input(f"Ağırlık KG ({yuk['agirlik_kg']}): ")
    if yeni_agirlik:
        yeni_agirlik = int(yeni_agirlik)
    else:
        yeni_agirlik = yuk["agirlik_kg"]

    yeni_hacim = input(f"Hacim m³ ({yuk['hacim_m3']}): ")
    if yeni_hacim:
        yeni_hacim = float(yeni_hacim)
    else:
        yeni_hacim = yuk["hacim_m3"]

    yeni_cikis = input(f"Çıkış Noktası ({yuk['cikis_noktasi']}): ") or yuk["cikis_noktasi"]
    yeni_varis = input(f"Varış Noktası ({yuk['varis_noktasi']}): ") or yuk["varis_noktasi"]

    print("Dorse tipleri virgülle: (mevcut:", yuk['uygun_dorse_tipleri'], ")")
    yeni_dorse = input("Yeni dorse listesi: ")

    if yeni_dorse.strip():
        yeni_dorse_listesi = [d.strip() for d in yeni_dorse.split(",")]
    else:
        yeni_dorse_listesi = yuk["uygun_dorse_tipleri"]

    yeni_durum = input(f"Durum ({yuk['durum']}): ") or yuk["durum"]

    # Güncelleme işlemi
    ambar_koleksiyonu.update_one(
        {"mal_adi": mal_adi},
        {"$set": {
            "mal_adi": yeni_mal_adi,
            "mal_cinsi": yeni_mal_cinsi,
            "agirlik_kg": yeni_agirlik,
            "hacim_m3": yeni_hacim,
            "cikis_noktasi": yeni_cikis,
            "varis_noktasi": yeni_varis,
            "uygun_dorse_tipleri": yeni_dorse_listesi,
            "durum": yeni_durum
        }}
    )

    print("✔ Ambar (Yük) başarıyla güncellendi.")
