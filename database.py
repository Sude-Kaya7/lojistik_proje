from pymongo import MongoClient

# ----------------------------------------------------------------------
# DİKKAT: MongoDB Bağlantı Adresini Kendi Adresinizle Değiştirin!
# ----------------------------------------------------------------------
# Eğer MongoDB'yi yerel makinenizde çalıştırıyorsanız:
MONGO_URI = "mongodb://localhost:27017/"


# Eğer MongoDB Atlas (Bulut) kullanıyorsanız, buraya Atlas bağlantı string'inizi yapıştırın.
# ----------------------------------------------------------------------

class DatabaseManager:
    """
    MongoDB bağlantısını kurar ve lojistik veriler için temel işlemleri (CRUD) yönetir.
    """

    def __init__(self):
        try:
            # MongoClient ile bağlantıyı kuruyoruz
            self.client = MongoClient(MONGO_URI)
            # Veri tabanını seçiyoruz. (LojistikDB yoksa otomatik oluşturulur.)
            self.db = self.client["LojistikDB"]
            print("INFO: MongoDB bağlantısı başarılı: LojistikDB")
        except Exception as e:
            # Bağlantı hatası durumunda kullanıcıyı bilgilendiriyoruz
            print(f"HATA: MongoDB bağlantısı kurulamadı. Sunucunuzun çalıştığından emin olun. Detay: {e}")

    def get_collection(self, collection_name):
        """Belirtilen koleksiyon (tablo) nesnesini döndürür."""
        return self.db[collection_name]

    # ------------------------------------------------------------------
    # Tır Yönetimi Fonksiyonları
    # ------------------------------------------------------------------

    def tır_ekle(self, plaka, kapasite, sofor_id):
        """Yeni bir tır kaydı ekler."""
        tirlar_col = self.get_collection("Tirlar")
        tirlar_col.insert_one({
            "plaka": plaka,
            "kapasite_ton": kapasite,
            "sofor_id": sofor_id,
            "mevcut_konum": "Garaj",  # Tırın ilk konumu
            "sevkiyatta_mi": False
        })
        print(f"INFO: Tır eklendi: {plaka}")

    def tırları_listele(self):
        """Veri tabanındaki tüm tırları bir liste olarak döndürür."""
        tirlar_col = self.get_collection("Tirlar")
        return list(tirlar_col.find({}))


# --- Test Alanı ---
if __name__ == "__main__":
    print("--- Veri Tabanı Yöneticisi Testi Başladı ---")
    db_manager = DatabaseManager()

    # Örnek tır ekleme
    db_manager.tır_ekle("34ABC123", 22, "SF001")
    db_manager.tır_ekle("06XYZ456", 24, "SF002")

    # Tüm tırları listeleme
    tirlar = db_manager.tırları_listele()
    print("\n--- Veri Tabanındaki Tırlar ---")
    if tirlar:
        for t in tirlar:
            # MongoDB'deki benzersiz ID'yi, plakayı ve kapasiteyi yazdırırız
            print(f"  ID: {t['_id']}, Plaka: {t['plaka']}, Kapasite: {t['kapasite_ton']} ton")
    else:
        print("Veri tabanında henüz tır kaydı yok.")

    print("--- Test Bitti ---")