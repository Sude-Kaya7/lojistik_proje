import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QDialog, QMainWindow,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QVBoxLayout, QHBoxLayout, QTabWidget, QListWidget,
    QSpinBox, QDoubleSpinBox, QFormLayout, QComboBox
)
from pymongo import MongoClient

# ================== MONGODB BAĞLANTISI ==================
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = client["LojistikDB"]
    kullanicilar = db["Kullanicilar"]
    tirler = db["tirler"]
    ambar = db["ambar"]
    client.server_info()
    print("✅ MongoDB Bağlantısı Başarılı!")
except Exception as e:
    print(f"❌ MongoDB Bağlantı Hatası: {e}")


# ================== KAYIT EKRANI (DÜZELTİLDİ) ==================
class KayitWindow(QDialog):
    def __init__(self, login_penceresi):
        super().__init__()
        self.login_penceresi = login_penceresi
        self.setWindowTitle("Personel Kayıt Ekranı")
        self.setMinimumWidth(400)

        # Giriş Alanları
        self.ad = QLineEdit()
        self.kadi = QLineEdit()
        self.sifre = QLineEdit()
        self.sifre.setEchoMode(QLineEdit.Password)
        self.tel = QLineEdit()
        self.adres = QLineEdit()
        self.cinsiyet = QComboBox()
        self.cinsiyet.addItems(["Erkek", "Kadın", "Belirtmek İstemiyorum"])

        # Tasarım
        layout = QFormLayout()
        layout.addRow(QLabel("📝 SİSTEME YENİ PERSONEL EKLE"))
        layout.addRow("Ad Soyad:", self.ad)
        layout.addRow("Kullanıcı Adı:", self.kadi)
        layout.addRow("Şifre:", self.sifre)
        layout.addRow("Telefon No:", self.tel)
        layout.addRow("Cinsiyet:", self.cinsiyet)
        layout.addRow("Adres:", self.adres)

        btn_kaydet = QPushButton("Kaydı Tamamla ve Veritabanına Yaz")
        btn_kaydet.clicked.connect(self.veriyi_kaydet)
        layout.addRow(btn_kaydet)
        self.setLayout(layout)

    def veriyi_kaydet(self):
        # strip() kullanarak boşluklardan kaynaklı 'zaten kayıtlı' hatasını önlüyoruz
        k_adi = self.kadi.text().strip()
        sifre_v = self.sifre.text().strip()

        if not k_adi or not sifre_v:
            QMessageBox.warning(self, "Hata", "Kullanıcı adı ve şifre zorunludur!")
            return

        # Veritabanında kontrol: None dönmeli
        mevcut = kullanicilar.find_one({"kullanici_adi": k_adi})

        if mevcut is not None:
            QMessageBox.warning(self, "Hata", f"'{k_adi}' kullanıcı adı zaten sistemde kayıtlı!")
            return

        # Kayıt İşlemi
        try:
            kullanicilar.insert_one({
                "ad": self.ad.text().strip(),
                "kullanici_adi": k_adi,
                "sifre": sifre_v,
                "telefon": self.tel.text().strip(),
                "cinsiyet": self.cinsiyet.currentText(),
                "adres": self.adres.text().strip()
            })
            QMessageBox.information(self, "Başarılı", "Kayıt başarıyla oluşturuldu!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Veritabanı Hatası", f"Kayıt yapılamadı: {e}")


# ================== GİRİŞ EKRANI ==================
class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lojistik Yönetim Girişi")
        self.setMinimumWidth(300)

        self.kadi = QLineEdit()
        self.sifre = QLineEdit()
        self.sifre.setEchoMode(QLineEdit.Password)

        btn_giris = QPushButton("Sisteme Giriş Yap")
        btn_kayit = QPushButton("Yeni Personel Kaydı")

        btn_giris.clicked.connect(self.giris_kontrol)
        btn_kayit.clicked.connect(self.kayit_ac)

        v = QVBoxLayout()
        v.addWidget(QLabel("🚛 LOJİSTİK YÖNETİM SİSTEMİ"))
        v.addWidget(QLabel("Kullanıcı Adı:"))
        v.addWidget(self.kadi)
        v.addWidget(QLabel("Şifre:"))
        v.addWidget(self.sifre)
        v.addWidget(btn_giris)
        v.addWidget(btn_kayit)
        self.setLayout(v)

    def kayit_ac(self):
        # Pencere kilitlenmesini önlemek için gizle-aç mantığı
        self.hide()
        self.kayit_pencere = KayitWindow(self)
        self.kayit_pencere.exec_()
        self.show()

    def giris_kontrol(self):
        user = kullanicilar.find_one({
            "kullanici_adi": self.kadi.text().strip(),
            "sifre": self.sifre.text().strip()
        })
        if user:
            self.accept()
        else:
            QMessageBox.warning(self, "Hata", "Hatalı kullanıcı adı veya şifre!")


# ================== ANA PANEL ==================
class AnaSistem(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lojistik Yönetim Sistemi v2.0")
        self.setMinimumSize(900, 600)

        tabs = QTabWidget()
        tabs.addTab(self.tir_tab(), "🚛 Tır Yönetimi")
        tabs.addTab(self.ambar_tab(), "📦 Ambar Yönetimi")
        tabs.addTab(self.eslestirme_tab(), "🔄 Akıllı Eşleştirme")
        tabs.addTab(self.takip_tab(), "🔍 Takip Sorgu")
        self.setCentralWidget(tabs)

    def tir_tab(self):
        w = QWidget();
        layout = QFormLayout()
        self.t_plaka = QLineEdit();
        self.t_model = QLineEdit();
        self.t_cins = QLineEdit()
        self.t_konum = QLineEdit();
        self.t_kapasite = QSpinBox();
        self.t_hacim = QDoubleSpinBox()
        self.t_kapasite.setRange(0, 100000);
        self.t_hacim.setRange(0, 1000)
        layout.addRow("Araç Plakası:", self.t_plaka)
        layout.addRow("Model/Marka:", self.t_model)
        layout.addRow("Araç Cinsi:", self.t_cins)
        layout.addRow("Kapasite (kg):", self.t_kapasite)
        layout.addRow("Hacim (m³):", self.t_hacim)
        layout.addRow("Güncel Durum (Yolda/Arıza/Teslim):", self.t_konum)
        btn = QPushButton("Aracı Kaydet");
        btn.clicked.connect(self.tir_kaydet)
        layout.addRow(btn);
        w.setLayout(layout);
        return w

    def tir_kaydet(self):
        plaka = self.t_plaka.text().upper().replace(" ", "").strip()
        # int() ve float() dönüşümü eşleştirme hatasını çözer
        tirler.update_one({"plaka": plaka}, {"$set": {
            "plaka": plaka, "model": self.t_model.text(), "cins": self.t_cins.text(),
            "kapasite": int(self.t_kapasite.value()), "hacim": float(self.t_hacim.value()),
            "konum": self.t_konum.text()
        }}, upsert=True)
        QMessageBox.information(self, "Bilgi", f"{plaka} başarıyla güncellendi.")

    def ambar_tab(self):
        w = QWidget();
        layout = QFormLayout()
        self.a_mal = QLineEdit();
        self.a_cins = QLineEdit();
        self.a_cikis = QLineEdit()
        self.a_varis = QLineEdit();
        self.a_agirlik = QSpinBox();
        self.a_hacim = QDoubleSpinBox()
        self.a_agirlik.setRange(0, 100000);
        self.a_hacim.setRange(0, 1000)
        layout.addRow("Malın Adı:", self.a_mal);
        layout.addRow("Cinsi:", self.a_cins)
        layout.addRow("Çıkış Şehri:", self.a_cikis);
        layout.addRow("Varış Şehri:", self.a_varis)
        layout.addRow("Ağırlık (kg):", self.a_agirlik);
        layout.addRow("Hacim (m³):", self.a_hacim)
        btn = QPushButton("Yükü Ambara Ekle");
        btn.clicked.connect(self.ambar_kaydet)
        layout.addRow(btn);
        w.setLayout(layout);
        return w

    def ambar_kaydet(self):
        ambar.insert_one({
            "mal": self.a_mal.text(), "mal_cins": self.a_cins.text(),
            "agirlik": int(self.a_agirlik.value()), "hacim": float(self.a_hacim.value()),
            "cikis": self.a_cikis.text(), "varis": self.a_varis.text()
        })
        QMessageBox.information(self, "Bilgi", "Yük kaydı tamamlandı.")

    def eslestirme_tab(self):
        w = QWidget();
        v = QVBoxLayout()
        self.list_eslesme = QListWidget()
        btn = QPushButton("🚛 Uygun Tırları ve Yükleri Eşleştir");
        btn.clicked.connect(self.akilli_eslestir)
        v.addWidget(btn);
        v.addWidget(self.list_eslesme);
        w.setLayout(v);
        return w

    def akilli_eslestir(self):
        self.list_eslesme.clear()
        try:
            t_list = list(tirler.find());
            y_list = list(ambar.find())
            found = False
            for y in y_list:
                # Veritabanındaki veriyi her ihtimale karşı sayıya zorluyoruz
                y_ag = int(y.get("agirlik", 0));
                y_ha = float(y.get("hacim", 0))
                for t in t_list:
                    t_kap = int(t.get("kapasite", 0));
                    t_ha = float(t.get("hacim", 0))
                    if t_kap >= y_ag and t_ha >= y_ha and y_ag > 0:
                        self.list_eslesme.addItem(
                            f"✅ ARAÇ: {t['plaka']} ➔ YÜK: {y['mal']} ({y['cikis']} -> {y['varis']})")
                        found = True;
                        break
            if not found: self.list_eslesme.addItem("❌ Şu an için uygun eşleşme bulunmuyor.")
        except Exception as e:
            print(f"Eşleştirme Hatası: {e}")

    def takip_tab(self):
        w = QWidget();
        v = QVBoxLayout()
        self.p_sorgu = QLineEdit();
        self.lbl_sonuc = QLabel("Plaka sorgusu bekleniyor...")
        btn = QPushButton("Tır Durumunu Sorgula");
        btn.clicked.connect(self.sorgula)
        v.addWidget(QLabel("Sorgulanacak Plaka:"));
        v.addWidget(self.p_sorgu);
        v.addWidget(btn);
        v.addWidget(self.lbl_sonuc)
        w.setLayout(v);
        return w

    def sorgula(self):
        plaka = self.p_sorgu.text().upper().replace(" ", "").strip()
        t = tirler.find_one({"plaka": plaka})
        if t:
            konum = t.get('konum', '').upper()
            self.lbl_sonuc.setText(f"📍 ARAÇ: {plaka} | MODEL: {t.get('model')} | DURUM: {konum}")
            if "TESLİM" in konum:
                QMessageBox.information(self, "BİLGİ", "✅ Teslimat başarılı.")
            elif "ARIZA" in konum:
                QMessageBox.critical(self, "BİLGİ", "⚠️ Araç arıza durumunda!")
            else:
                QMessageBox.warning(self, "BİLGİ", f"🚚 Araç yolda. (Konum: {konum})")
        else:
            self.lbl_sonuc.setText(f"❌ '{plaka}' bulunamadı!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    login = LoginWindow()
    if login.exec_():
        ana = AnaSistem();
        ana.show()
        sys.exit(app.exec_())