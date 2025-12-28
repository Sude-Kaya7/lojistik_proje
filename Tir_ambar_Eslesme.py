# ------------------ GEREKLİ KÜTÜPHANELER ------------------
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QListWidgetItem
from PyQt5 import uic
from pymongo import MongoClient
from datetime import datetime
import sys


# ------------------ MONGODB BAĞLANTISI ------------------
try:
    client = MongoClient("mongodb://localhost:27017/")
    client.admin.command("ping")
    db = client["lojistik"]

    tir_koleksiyonu = db["tirler"]
    ambar_koleksiyonu = db["ambar"]
    eslesme_koleksiyonu = db["eslesmeler"]

    print("✅ MongoDB Bağlantısı Başarılı!")
except Exception as e:
    print("❌ MongoDB Hatası:", e)
    sys.exit()


# ------------------ YÜK UYGUNLUK KONTROLÜ ------------------
def uygun_yukleri_bul(tir):
    uygunlar = []

    kalan_agirlik = tir.get("yuk_kapasitesi_kg", 0)
    kalan_hacim = tir.get("hacim_m3", 0)

    yukler = list(ambar_koleksiyonu.find({"durum": "Beklemede"}))

    for yuk in yukler:
        try:
            # 🔒 GÜVENLİ ALAN OKUMA
            agirlik = yuk.get("agirlik_kg", 0)
            hacim = yuk.get("hacim_m3", 0)
            cikis = yuk.get("cikis_noktasi")
            uygun_dorse = yuk.get("uygun_dorse_tipleri", [])

            if not cikis or agirlik <= 0 or hacim <= 0:
                continue

            if cikis != tir.get("konum"):
                continue

            if tir.get("dorse_tipi") not in uygun_dorse:
                continue

            if agirlik > kalan_agirlik or hacim > kalan_hacim:
                continue

            uygunlar.append(yuk)
            kalan_agirlik -= agirlik
            kalan_hacim -= hacim

        except Exception as hata:
            print("Eşleştirme Hatası:", hata)

    return uygunlar


# ------------------ EŞLEŞME KAYDI ------------------
def eslesme_kaydet(tir, yukler):
    if not yukler:
        return "Eşleşecek yük yok."

    belge = {
        "tir_plaka": tir.get("plaka"),
        "yukler": [y["_id"] for y in yukler],
        "toplam_agirlik": sum(y.get("agirlik_kg", 0) for y in yukler),
        "toplam_hacim": sum(y.get("hacim_m3", 0) for y in yukler),
        "tarih": datetime.now(),
        "durum": "Hazırlanıyor"
    }

    eslesme_koleksiyonu.insert_one(belge)

    ambar_koleksiyonu.update_many(
        {"_id": {"$in": belge["yukler"]}},
        {"$set": {"durum": "Eşleşti"}}
    )

    tir_koleksiyonu.update_one(
        {"_id": tir["_id"]},
        {"$set": {"durum": "Yüklenecek"}}
    )

    return "✅ Eşleştirme başarıyla kaydedildi!"


# ------------------ ARAYÜZ SINIFI ------------------
class EslesmeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("eslesme_yonetim_formu.ui", self)

        self.secili_tir = None
        self.uygun_yukler = []

        self.list_tirler.itemClicked.connect(self.tir_secildi)
        self.btn_eslestir.clicked.connect(self.eslesme_onayla)

        self.tirleri_yukle()
        self.setWindowTitle("TIR - Ambar Eşleştirme Sistemi")

    # ------------------
    def tirleri_yukle(self):
        self.list_tirler.clear()
        self.list_yukler.clear()

        tirler = list(tir_koleksiyonu.find({"durum": "Müsait"}))

        for tir in tirler:
            item = QListWidgetItem(
                f"{tir.get('plaka', 'PLAKA YOK')} | {tir.get('konum', '-')}"
            )
            item.setData(1, tir["_id"])
            self.list_tirler.addItem(item)

    # ------------------
    def tir_secildi(self, item):
        tir_id = item.data(1)
        tir = tir_koleksiyonu.find_one({"_id": tir_id})

        if not tir:
            return

        self.secili_tir = tir

        self.lbl_tir_plaka.setText(tir.get("plaka", "-"))
        self.lbl_tir_kapasite.setText(
            f"{tir.get('yuk_kapasitesi_kg', 0)} kg / {tir.get('hacim_m3', 0)} m³"
        )
        self.lbl_tir_dorse.setText(tir.get("dorse_tipi", "-"))
        self.lbl_tir_konum.setText(tir.get("konum", "-"))

        self.yukleri_goster()

    # ------------------
    def yukleri_goster(self):
        self.list_yukler.clear()
        self.uygun_yukler = uygun_yukleri_bul(self.secili_tir)

        if not self.uygun_yukler:
            self.list_yukler.addItem("Uygun yük bulunamadı.")
            return

        for yuk in self.uygun_yukler:
            # 🔥 HATAYI BİTİREN SATIR
            isim = yuk.get("mal_adi") or yuk.get("mal") or yuk.get("urun_adi") or "İsimsiz Yük"

            self.list_yukler.addItem(
                f"{isim} | {yuk.get('agirlik_kg', 0)} kg | "
                f"{yuk.get('cikis_noktasi', '?')} → {yuk.get('varis_noktasi', '?')}"
            )

    # ------------------
    def eslesme_onayla(self):
        if not self.secili_tir or not self.uygun_yukler:
            QMessageBox.warning(self, "Uyarı", "Eşleştirme yapılamaz.")
            return

        cevap = QMessageBox.question(
            self, "Onay",
            "Eşleştirme yapılsın mı?",
            QMessageBox.Yes | QMessageBox.No
        )

        if cevap == QMessageBox.Yes:
            mesaj = eslesme_kaydet(self.secili_tir, self.uygun_yukler)
            QMessageBox.information(self, "Sonuç", mesaj)
            self.tirleri_yukle()


# ------------------ ÇALIŞTIR ------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = EslesmeApp()
    pencere.show()
    sys.exit(app.exec_())
