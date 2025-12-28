from dataclasses import dataclass, asdict, field
from datetime import datetime
from pymongo import MongoClient
# import os # Artık ihtiyacımız yok

# PyQt5 importları
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5 import uic

# === 1. VERİTABANI ve VERİ SINIFI ===

# MongoDB bağlantısı
try:
    # Lütfen 'mongodb://localhost:27017/' adresinin doğru çalıştığından emin olun
    client = MongoClient("mongodb://localhost:27017/")
    client.admin.command('ping')
    db = client["lojistik"]
    tir_koleksiyonu = db["tirler"]
    print("➡ MongoDB bağlantısı kuruldu.")
except Exception as e:
    print(f"❌ MongoDB bağlantı hatası: {e}")


@dataclass
class Tir:
    plaka: str
    marka: str
    model: str
    yuk_kapasitesi_kg: int
    dorse_tipi: str
    surucu_adi: str
    surucu_tel: str
    konum: str
    durum: str = "Uygun"
    son_guncelleme: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return asdict(self)


def tir_mongo_kaydet(tir):
    """Tir nesnesini MongoDB'ye kaydeder ve geri bildirim mesajı döndürür."""
    global tir_koleksiyonu  # Global koleksiyona erişim

    if 'tir_koleksiyonu' not in globals() or not isinstance(tir_koleksiyonu,
                                                            client.get_database("lojistik")["tirler"].__class__):
        return "❌ MongoDB bağlantısı kurulamadığı için kayıt yapılamadı."

    # Aynı plakanın kayıtlı olup olmadığını kontrol et
    if tir_koleksiyonu.find_one({"plaka": tir.plaka}):
        # Uyarı döndür ancak yeni kaydı ekleme (Plaka benzersiz olmalı kuralına uyduk)
        return f"⚠ Hata: Bu plaka zaten kayıtlı ({tir.plaka}). Plaka benzersiz olmalıdır."

    tir_koleksiyonu.insert_one(tir.to_dict())
    mesaj = f"✔ TIR ({tir.plaka}) MongoDB'ye başarıyla kaydedildi."
    return mesaj



# === 2. PYQT5 ARAYÜZ MANTIĞI ===

class TirKayitApp(QMainWindow):
    """Qt Designer'da tasarlanan arayüzü yükler ve kayıt mantığını yönetir."""

    def __init__(self):
        super(TirKayitApp, self).__init__()  # Doğru Python 2/3 uyumlu çağrı

        # --- BURADAKİ UI YÜKLEME KISMI BASİTLEŞTİRİLDİ ---
        # Dosya yolu sorunu yaşamamak için sadece dosya adı kullanılıyor.
        # Bu, `Tirlar.py` ve `tir_kayit_formu.ui` dosyalarının
        # aynı klasörde olmasını KESİNLİKLE gerektirir.
        ui_file_name = 'tir_kayit_formu.ui'

        # UI Dosyasını Yükle
        try:
            # SADECE UI DOSYA ADINI KULLANIYORUZ
            uic.loadUi(ui_file_name, self)
        except FileNotFoundError:
            # Eğer dosya bulunamazsa kritik hata gösterilir.
            QMessageBox.critical(self, "HATA",
                                 f"UI Dosyası bulunamadı: '{ui_file_name}'\nLütfen {ui_file_name} dosyasının Tirlar.py ile aynı klasörde olduğundan emin olun.")
            return

        # Diğer ayarlamalar
        self.setWindowTitle("Lojistik Yönetim Sistemi - Yeni Kayıt")

        # Buton Sinyalini Bağla
        # UI dosyasındaki objectName'in 'btn_kaydet' (tümü küçük harf) olduğundan emin olun.
        try:
            self.btn_kaydet.clicked.connect(self.kayit_yap)
        except AttributeError as ae:
            # Bu hata, UI yüklendiği halde (FileNotFoundError almadık)
            # ancak butonu bulamadığı anlamına gelir. Bu genellikle büyük/küçük harf hatasıdır.
            QMessageBox.critical(self, "HATA",
                                 f"Buton bağlantı hatası: {ae}\nLütfen UI dosyasındaki 'Kaydet' butonunun objectName değerinin 'btn_kaydet' olduğundan emin olun.")
            return

    def kayit_yap(self):
        """Butona tıklandığında çalışır, formdan verileri çeker ve kaydeder."""
        try:
            # Widget'lardan verileri çek (Tasarımda verdiğiniz 'objectName'leri kullanıyoruz!)
            plaka = self.txt_plaka.text().strip().upper()
            marka = self.txt_marka.text().strip()
            model = self.txt_model.text().strip()
            # spn_kapasite: UI dosyasında Spin Box kullandığınız varsayılmıştır
            yuk_kapasitesi_kg = self.spn_kapasite.value()
            dorse_tipi = self.txt_dorse_tipi.text().strip()
            surucu_adi = self.txt_surucu_adi.text().strip()
            surucu_tel = self.txt_surucu_tel.text().strip()
            konum = self.txt_konum.text().strip()

            # Zorunlu alan kontrolü
            if not plaka or not surucu_adi or yuk_kapasitesi_kg == 0:
                QMessageBox.warning(self, "Eksik Bilgi",
                                    "Plaka, Sürücü Adı ve Yük Kapasitesi sıfırdan büyük olmalıdır.")
                return

            # Tir nesnesini oluştur
            yeni_tir = Tir(
                plaka=plaka,
                marka=marka,
                model=model,
                yuk_kapasitesi_kg=yuk_kapasitesi_kg,
                dorse_tipi=dorse_tipi,
                surucu_adi=surucu_adi,
                surucu_tel=surucu_tel,
                konum=konum
            )

            # MongoDB'ye kaydet
            sonuc_mesaji = tir_mongo_kaydet(yeni_tir)

            # Kullanıcıya geri bildirim göster
            if "başarıyla kaydedildi" in sonuc_mesaji:
                QMessageBox.information(self, "Başarılı", sonuc_mesaji)
                self.formu_temizle()
            else:
                QMessageBox.warning(self, "Kayıt Uyarısı", sonuc_mesaji)

        except AttributeError as ae:
            # Eğer buraya düşerse, txt_plaka, spn_kapasite gibi bir alanın adı yanlıştır.
            QMessageBox.critical(self, "HATA",
                                 f"Form alanı okuma hatası: {ae}\nLütfen tüm alan adlarını UI dosyasında kontrol edin.")

        except Exception as e:
            QMessageBox.critical(self, "HATA", f"Kayıt sırasında beklenmeyen bir hata oluştu: {e}")

    def formu_temizle(self):
        """Tüm giriş alanlarını temizler."""
        # Widget'ların clear metotlarını çağırmadan önce var olduklarını kontrol etmek iyi bir uygulamadır.
        if hasattr(self, 'txt_plaka'): self.txt_plaka.clear()
        if hasattr(self, 'txt_marka'): self.txt_marka.clear()
        if hasattr(self, 'txt_model'): self.txt_model.clear()
        if hasattr(self, 'spn_kapasite'): self.spn_kapasite.setValue(0)
        if hasattr(self, 'txt_dorse_tipi'): self.txt_dorse_tipi.clear()
        if hasattr(self, 'txt_surucu_adi'): self.txt_surucu_adi.clear()
        if hasattr(self, 'txt_surucu_tel'): self.txt_surucu_tel.clear()
        if hasattr(self, 'txt_konum'): self.txt_konum.clear()


if __name__ == "__main__":
    app = QApplication([])
    pencere = TirKayitApp()
    # Pencerenin gösterilmeden önce dosya hatası alıp almadığını kontrol et
    if hasattr(pencere, 'btn_kaydet'):
        pencere.show()
    app.exec_()