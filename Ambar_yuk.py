import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5 import uic
from pymongo import MongoClient
from dataclasses import dataclass, asdict, field
from datetime import datetime

# === 1. VERİTABANI BAĞLANTISI ===
client = MongoClient("mongodb://localhost:27017/")
db = client["lojistik"]
# Koleksiyonları tanımlıyoruz
tir_koleksiyonu = db["tirler"]
ambar_koleksiyonu = db["ambar"]


# === 2. VERİ SINIFLARI (DATACLASSES) ===
@dataclass
class Tir:
    plaka: str
    marka: str
    model: str
    kapasite: int
    dorse_tipi: str
    surucu_adi: str
    surucu_tel: str
    konum: str


@dataclass
class Ambar:
    mal_adi: str
    mal_cinsi: str
    agirlik_kg: int
    cikis_noktasi: str
    varis_noktasi: str
    uygun_dorse_tipleri: list
    durum: str = "Beklemede"
    olusturulma_tarihi: datetime = field(default_factory=datetime.now)


# === 3. ANA UYGULAMA SINIFI ===
class LojistikUygulamasi(QMainWindow):
    def __init__(self):
        super().__init__()

        # UI Dosyasını Yükle (Main_window.ui dosyanla aynı isimde olmalı)
        try:
            uic.loadUi('Main_window.ui', self)
        except Exception as e:
            print(f"UI Yükleme Hatası: {e}")
            return

        # --- BUTON BAĞLANTILARI ---
        # Tasarımdaki objectName'lerin birebir aynı olması zorunludur.
        self.btn_yeni_kaydet.clicked.connect(self.tir_kaydet)  # TIR Sekmesi Kaydet Butonu
        self.btn_mal_kayit.clicked.connect(self.ambar_kaydet)  # Ambar Sekmesi Kaydet Butonu

    # --- TIR KAYIT FONKSİYONU ---
    def tir_kaydet(self):
        try:
            yeni_tir = Tir(
                plaka=self.txt_plaka.text().strip(),
                marka=self.txt_marka.text().strip(),
                model=self.txt_model.text().strip(),
                kapasite=self.spn_kapasite.value(),
                dorse_tipi=self.txt_dorse_tipi.text().strip(),
                surucu_adi=self.txt_surucu_adi.text().strip(),
                surucu_tel=self.txt_surucu_tel.text().strip(),
                konum=self.txt_konum.text().strip()
            )
            # MongoDB Kaydı
            tir_koleksiyonu.insert_one(asdict(yeni_tir))
            QMessageBox.information(self, "Başarılı", f"{yeni_tir.plaka} plakalı TIR kaydedildi!")
            self.formu_temizle_tir()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"TIR Kaydı Hatası: {e}")

    # --- AMBAR KAYIT FONKSİYONU ---
    def ambar_kaydet(self):
        try:
            yeni_yuk = Ambar(
                mal_adi=self.txt_mal_adi.text().strip(),
                mal_cinsi=self.cmb_mal_cinsi.currentText(),
                agirlik_kg=self.spn_agirlik_kg.value(),
                cikis_noktasi=self.txt_cikis_noktasi.text().strip(),
                varis_noktasi=self.txt_varis_noktasi.text().strip(),
                uygun_dorse_tipleri=[d.strip() for d in self.txt_dorse_tipleri.text().split(",") if d.strip()]
            )
            # MongoDB Kaydı
            ambar_koleksiyonu.insert_one(asdict(yeni_yuk))
            QMessageBox.information(self, "Başarılı", f"{yeni_yuk.mal_adi} ambara kaydedildi!")
            self.formu_temizle_ambar()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Ambar Kaydı Hatası: {e}")

    # --- FORM TEMİZLEME ---
    def formu_temizle_tir(self):
        self.txt_plaka.clear()
        self.txt_marka.clear()
        self.spn_kapasite.setValue(0)

    def formu_temizle_ambar(self):
        self.txt_mal_adi.clear()
        self.spn_agirlik_kg.setValue(0)
        self.txt_dorse_tipleri.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LojistikUygulamasi()
    window.show()
    sys.exit(app.exec_())