from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["lojistik"]
tir_koleksiyonu = db["tirler"]

def tir_guncelle():
    print("\n=== TIR GÜNCELLEME ===")
    plaka = input("Güncellenecek TIR plakası: ").strip()

    tir = tir_koleksiyonu.find_one({"plaka": plaka})

    if not tir:
        print("❌ Bu plakada TIR bulunamadı!")
        return

    print("\n📌 Mevcut TIR Bilgileri:")
    for key, val in tir.items():
        if key != "_id":
            print(f"{key}: {val}")

    print("\n⚙ Boş bırakırsan eski bilgi korunur.\n")

    yeni_marka = input(f"Marka ({tir['marka']}): ") or tir['marka']
    yeni_model = input(f"Model ({tir['model']}): ") or tir['model']

    yeni_kapasite = input(f"Yük Kapasitesi ({tir['yuk_kapasitesi_kg']}): ")
    yeni_kapasite = int(yeni_kapasite) if yeni_kapasite else tir["yuk_kapasitesi_kg"]

    yeni_dorse = input(f"Dorse Tipi ({tir['dorse_tipi']}): ") or tir['dorse_tipi']
    yeni_surucu = input(f"Sürücü Adı ({tir['surucu_adi']}): ") or tir['surucu_adi']
    yeni_tel = input(f"Sürücü Tel ({tir['surucu_tel']}): ") or tir['surucu_tel']
    yeni_konum = input(f"Konum ({tir['konum']}): ") or tir['konum']
    yeni_durum = input(f"Durum ({tir['durum']}): ") or tir['durum']

    tir_koleksiyonu.update_one(
        {"plaka": plaka},
        {"$set": {
            "marka": yeni_marka,
            "model": yeni_model,
            "yuk_kapasitesi_kg": yeni_kapasite,
            "dorse_tipi": yeni_dorse,
            "surucu_adi": yeni_surucu,
            "surucu_tel": yeni_tel,
            "konum": yeni_konum,
            "durum": yeni_durum
        }}
    )

    print("✔ TIR başarıyla güncellendi.")
