import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5 import uic
from pymongo import MongoClient

# === 1. MONGODB BAĞLANTISI ===
try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client["lojistik_veritabani"]
    tir_col = db["tirler"]
    ambar_col = db["ambar"]
    # Bağlantıyı test et
    client.server_info()
except:
    print("HATA: MongoDB çalışmıyor! Lütfen MongoDB'yi başlatın.")


class LojistikUygulamasi(QMainWindow):
    def __init__(self):
        super().__init__()

        # === 2. TASARIM DOSYASINI YÜKLE ===
        # Designer'da verdiğin .ui dosya adını buraya tam yaz
        try:
            uic.loadUi('Ana_Ekran.ui', self)
        except FileNotFoundError:
            print("HATA: 'Ana_Ekran.ui' dosyası bulunamadı! Dosya ismini kontrol et.")

        # === 3. SAYFA GEÇİŞLERİ (SOL MENÜ) ===
        # Buton isimlerin Designer'dakilerle birebir aynı olmalı
        self.btn_menu_ana.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(0))
        self.btn_menu_tir.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(1))
        self.btn_menu_ambar.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(2))
        self.btn_menu_eslesme.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(3))

        # === 4. İŞLEM BUTONLARI ===
        self.btn_tir_kaydet.clicked.connect(self.tir_islem)
        self.btn_ambar_kaydet.clicked.connect(self.ambar_islem)

        # Uygulama açıldığında sayıları getir
        self.sayilari_guncelle()

    def sayilari_guncelle(self):
        """Ana sayfadaki toplam adetleri günceller"""
        try:
            t_tir = tir_col.count_documents({})
            t_yuk = ambar_col.count_documents({})
            # Eğer ana sayfada label isimlerin varsa bunları kullan:
            if hasattr(self, 'lbl_toplam_tir'): self.lbl_toplam_tir.setText(str(t_tir))
            if hasattr(self, 'lbl_toplam_ambar'): self.lbl_toplam_ambar.setText(str(t_yuk))
        except:
            pass

    # === 5. TIR KAYIT / GÜNCELLEME MANTIĞI ===
    def tir_islem(self):
        plaka = self.txt_plaka.text().strip().upper()
        if not plaka:
            QMessageBox.warning(self, "Uyarı", "Plaka alanını boş bırakamazsınız!")
            return

        tir_verisi = {
            "plaka": plaka,
            "marka": self.txt_marka.text(),
            "model": self.txt_model.text(),
            "kapasite": self.txt_kapasite.text(),
            "surucu": self.txt_surucu.text(),
            "tel": self.txt_tel.text(),
            "durum": "Müsait"
        }

        # Varsa güncelle (Update), yoksa yeni kayıt aç (Upsert)
        tir_col.update_one({"plaka": plaka}, {"$set": tir_verisi}, upsert=True)
        QMessageBox.information(self, "Sistem Mesajı", f"{plaka} başarıyla kaydedildi.")
        self.sayilari_guncelle()

    # === 6. AMBAR KAYIT / GÜNCELLEME MANTIĞI ===
    def ambar_islem(self):
        mal = self.txt_mal_adi.text().strip()
        if not mal:
            QMessageBox.warning(self, "Uyarı", "Mal adını boş bırakamazsınız!")
            return

        ambar_verisi = {
            "mal_adi": mal,
            "agirlik": self.txt_agirlik.text(),
            "cikis": self.txt_cikis.text(),
            "varis": self.txt_varis.text(),
            "durum": "Bekliyor"
        }

        ambar_col.update_one({"mal_adi": mal}, {"$set": ambar_verisi}, upsert=True)
        QMessageBox.information(self, "Sistem Mesajı", f"{mal} yükü ambar listesine eklendi.")
        self.sayilari_guncelle()


# === UYGULAMAYI BAŞLAT ===
if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = LojistikUygulamasi()
    pencere.show()
    sys.exit(app.exec_())