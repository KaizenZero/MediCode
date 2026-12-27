# medicode_v10_advanced.py
import sys, random, json, os, re, html
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton,
    QLabel, QHBoxLayout, QFileDialog, QComboBox, QDialog, QFormLayout, 
    QCalendarWidget, QScrollArea, QFrame, QGridLayout, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt5.QtGui import QFont, QPixmap, QPainter, QColor, QLinearGradient, QDesktopServices
from PyQt5.QtCore import QRect, QUrl, QUrlQuery

# Transformers ve torch importları
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError as e:
    print(f"❌ Gerekli kütüphaneler yüklenmemiş: {e}")
    print("🔧 Lütfen şu komutları çalıştırın:")
    print("pip install torch transformers")
    TRANSFORMERS_AVAILABLE = False

KLASOR = os.path.dirname(os.path.abspath(__file__))

# ------------------- MEDICODE ASISTAN SINIFI -------------------
class MedicodeAsistan:
    def __init__(self, model_path="gorkemgoknar/gpt2-small-turkish", saglik_dosyasi=os.path.join(KLASOR, "dataset.json")):
        print("🔄 Medicode Asistan yükleniyor...")
        
        if not TRANSFORMERS_AVAILABLE:
            print("❌ Transformers kütüphanesi kullanılamıyor!")
            self.model = None
            self.tokenizer = None
            self.saglik_bilgileri = self._saglik_bilgilerini_yukle(saglik_dosyasi)
            return
        
        # Model yükle
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForCausalLM.from_pretrained(model_path, device_map="auto", dtype=torch.float16)
            self.model.eval()
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
        except Exception as e:
            print(f"❌ Model yüklenirken hata: {e}")
            self.model = None
            self.tokenizer = None
        
        # Sağlık bilgilerini yükle
        self.saglik_bilgileri = self._saglik_bilgilerini_yukle(saglik_dosyasi)
        
        print(f"✅ Medicode Asistan hazır! {len(self.saglik_bilgileri)} konu yüklendi.")
        print(f"📋 Yüklenen konular: {list(self.saglik_bilgileri.keys())}")

    def _saglik_bilgilerini_yukle(self, dosya_adi):
        """Sağlık bilgilerini JSON dosyasından yükler"""
        try:
            with open(dosya_adi, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"📁 JSON dosyasından {len(data)} konu yüklendi")
                return data
        except FileNotFoundError:
            print(f"❌ {dosya_adi} dosyası bulunamadı! Varsayılan veriler kullanılıyor.")
            return self._varsayilan_saglik_verisi()
        except json.JSONDecodeError:
            print(f"❌ {dosya_adi} dosyası bozuk! Varsayılan veriler kullanılıyor.")
            return self._varsayilan_saglik_verisi()

    def _varsayilan_saglik_verisi(self):
        """Varsayılan sağlık verileri - 30 KONU"""
        tum_konular = {
            "bağışıklık": {
                "açıklama": "Bağışıklık Sistemi Güçlendirme",
                "bilgi": "Bağışıklık sistemi vücudu hastalıklara karşı korur. Düzenli uyku, dengeli beslenme ve egzersizle güçlendirilebilir.",
                "öneriler": ["C vitamini içeren besinler tüketin", "Düzenli uyuyun", "Stresi yönetin", "Bol su için", "Düzenli egzersiz yapın"]
            },
            "soğuk algınlığı": {
                "açıklama": "Soğuk Algınlığı ve Grip",
                "bilgi": "Soğuk algınlığı virüslerin neden olduğu üst solunum yolu enfeksiyonudur. Burun akıntısı, hapşırık ve boğaz ağrısı ile kendini gösterir.",
                "öneriler": ["Bol dinlenin", "C vitamini alın", "Sıvı tüketimini artırın", "Ilık bitki çayları için", "Burun tıkanıklığı için tuzlu su kullanın"]
            },
            "migren": {
                "açıklama": "Migren Baş Ağrıları",
                "bilgi": "Migren genellikle zonklayıcı, şiddetli baş ağrısına neden olan nörolojik bir durumdur.",
                "öneriler": ["Stresten uzak durun", "Düzenli uyku uyuyun", "Parlak ışıklardan kaçının", "Yeterli su tüketin", "Kafein alımını sınırlandırın"]
            },
            "stres": {
                "açıklama": "Stres Yönetimi",
                "bilgi": "Stres, vücudun çeşitli içsel ve dışsal uyaranlara verdiği otomatik tepkidir.",
                "öneriler": ["Derin nefes egzersizleri yapın", "Düzenli meditasyon yapın", "Fiziksel aktiviteyi artırın", "Sosyal destek alın", "Zaman yönetimi becerilerinizi geliştirin"]
            },
            "beslenme": {
                "açıklama": "Sağlıklı Beslenme",
                "bilgi": "Dengeli beslenme, vücudun ihtiyaç duyduğu tüm besin ögelerini yeterli miktarda almasıdır.",
                "öneriler": ["Sebze ve meyve tüketimini artırın", "İşlenmiş gıdalardan kaçının", "Yeterli protein alın", "Sağlıklı yağlar tüketin", "Şeker ve tuz alımını sınırlandırın"]
            },
            "uyku": {
                "açıklama": "Kaliteli Uyku Düzeni",
                "bilgi": "Kaliteli uyku fiziksel ve zihinsel sağlık için hayati öneme sahiptir.",
                "öneriler": ["Düzenli uyku saatleri belirleyin", "Yatak odasını karanlık ve sessiz tutun", "Yatmadan önce elektronik cihazlardan uzak durun", "Kafeinli içecekleri akşam saatlerinde tüketmeyin", "Rahat bir yatak ortamı oluşturun"]
            },
            "kalp sağlığı": {
                "açıklama": "Kalp ve Damar Sağlığı",
                "bilgi": "Kalp sağlığı, genel sağlığın en önemli göstergelerinden biridir.",
                "öneriler": ["Düzenli kardiyo egzersizleri yapın", "Doymuş yağ tüketimini azaltın", "Tansiyonunuzu kontrol altında tutun", "Sigara ve alkolden uzak durun", "Stresi yönetmeyi öğrenin"]
            },
            "diyabet": {
                "açıklama": "Diyabet Yönetimi",
                "bilgi": "Diyabet, kan şekeri seviyelerinin yüksek olması ile karakterize kronik bir hastalıktır.",
                "öneriler": ["Düzenli kan şekeri takibi yapın", "Dengeli ve düzenli beslenin", "Fiziksel aktiviteyi artırın", "Doktor kontrollerini aksatmayın", "İlaçlarınızı düzenli kullanın"]
            },
            "cilt sağlığı": {
                "açıklama": "Cilt Bakımı ve Sağlığı",
                "bilgi": "Cilt sağlığı, genel sağlığın yansımasıdır ve düzenli bakım gerektirir.",
                "öneriler": ["Güneş koruyucu kullanın", "Cildinizi düzenli nemlendirin", "Bol su için", "Sağlıklı beslenin", "Sigara ve alkolden uzak durun"]
            },
            "eklem ağrıları": {
                "açıklama": "Eklem ve Kas Ağrıları",
                "bilgi": "Eklem ağrıları hareket kabiliyetini etkileyen yaygın bir sağlık sorunudur.",
                "öneriler": ["Düzenli egzersiz yapın", "Sağlıklı kilonuzu koruyun", "Doğru duruş pozisyonlarına dikkat edin", "Omega-3 takviyeleri alın", "Ağır yük kaldırmaktan kaçının"]
            },
            "sindirim": {
                "açıklama": "Sindirim Sistemi Sağlığı",
                "bilgi": "Sindirim sistemi sağlığı, genel sağlık durumunu doğrudan etkiler.",
                "öneriler": ["Lifli gıdalar tüketin", "Bol su için", "Düzenli egzersiz yapın", "Stresten uzak durun", "Probiyotik gıdalar tüketin"]
            },
            "göz sağlığı": {
                "açıklama": "Göz Bakımı ve Sağlığı",
                "bilgi": "Göz sağlığı, yaşam kalitesini doğrudan etkileyen önemli bir konudur.",
                "öneriler": ["Düzenli göz muayenesi yaptırın", "Ekran kullanımını sınırlandırın", "Güneş gözlüğü kullanın", "Omega-3 ve A vitamini alın", "Gözlerinizi dinlendirin"]
            },
            "alerjiler": {
                "açıklama": "Alerjik Reaksiyonlar",
                "bilgi": "Alerjiler, bağışıklık sisteminin normalde zararsız maddelere aşırı tepki vermesidir.",
                "öneriler": ["Alerjenlerden uzak durun", "Doktorunuzun önerdiği ilaçları kullanın", "Ev tozu akarlarına karşı önlem alın", "Polen mevsiminde dikkatli olun", "Alerji testi yaptırın"]
            },
            "kolesterol": {
                "açıklama": "Kolesterol Kontrolü",
                "bilgi": "Kolesterol seviyelerinin dengede tutulması kalp sağlığı için önemlidir.",
                "öneriler": ["Doymuş yağ tüketimini azaltın", "Lifli gıdalar tüketin", "Düzenli egzersiz yapın", "Sağlıklı kilonuzu koruyun", "Sigara ve alkolden uzak durun"]
            },
            "tansiyon": {
                "açıklama": "Tansiyon Kontrolü",
                "bilgi": "Kan basıncının normal seviyelerde tutulması kalp sağlığı için kritiktir.",
                "öneriler": ["Tuz tüketimini azaltın", "Düzenli egzersiz yapın", "Stresi yönetin", "Sağlıklı beslenin", "Düzenli tansiyon ölçümü yapın"]
            },
            "kronik yorgunluk": {
                "açıklama": "Kronik Yorgunluk Sendromu",
                "bilgi": "Sürekli yorgunluk hissi ve enerji eksikliği ile karakterize bir durumdur.",
                "öneriler": ["Düzenli uyku düzeni oluşturun", "Stresi azaltın", "Dengeli beslenin", "Hafif egzersizler yapın", "Doktor kontrolünden geçin"]
            },
            "osteoporoz": {
                "açıklama": "Kemik Sağlığı ve Osteoporoz",
                "bilgi": "Kemik yoğunluğunun azalması ile karakterize bir kemik hastalığıdır.",
                "öneriler": ["Kalsiyum ve D vitamini alın", "Düzenli egzersiz yapın", "Sigara ve alkolden uzak durun", "Dengeli beslenin", "Doktor kontrollerini aksatmayın"]
            },
            "solunum": {
                "açıklama": "Solunum Sistemi Sağlığı",
                "bilgi": "Solunum sistemi sağlığı, yaşam kalitesini doğrudan etkiler.",
                "öneriler": ["Sigara ve kirli havadan uzak durun", "Düzenli egzersiz yapın", "Bol su için", "Nefes egzersizleri yapın", "Aşılarınızı yaptırın"]
            },
            "mental sağlık": {
                "açıklama": "Ruh ve Mental Sağlık",
                "bilgi": "Mental sağlık, genel sağlığın ayrılmaz bir parçasıdır.",
                "öneriler": ["Düzenli egzersiz yapın", "Sosyal bağlarınızı güçlendirin", "Stres yönetimi teknikleri öğrenin", "Profesyonel destek almaktan çekinmeyin", "Kendinize zaman ayırın"]
            },
            "ağız sağlığı": {
                "açıklama": "Ağız ve Diş Sağlığı",
                "bilgi": "Ağız sağlığı genel sağlığın önemli bir göstergesidir.",
                "öneriler": ["Günde iki kez dişlerinizi fırçalayın", "Düzenli diş kontrolü yaptırın", "Diş ipi kullanın", "Şekerli gıdaları sınırlandırın", "Sigara kullanmayın"]
            },
            "kanser": {
                "açıklama": "Kanserden Korunma",
                "bilgi": "Kanserden korunmak için sağlıklı yaşam tarzı önemlidir.",
                "öneriler": ["Sigara ve alkolden uzak durun", "Sağlıklı beslenin", "Düzenli egzersiz yapın", "Güneşten korunun", "Düzenli check-up yaptırın"]
            },
            "böbrek sağlığı": {
                "açıklama": "Böbrek Sağlığı",
                "bilgi": "Böbrekler vücudun temizlik merkezleridir.",
                "öneriler": ["Bol su için", "Tuz tüketimini azaltın", "Düzenli egzersiz yapın", "Sigara kullanmayın", "Doktor kontrollerini aksatmayın"]
            },
            "karaciğer sağlığı": {
                "açıklama": "Karaciğer Sağlığı",
                "bilgi": "Karaciğer vücudun en önemli detoks organıdır.",
                "öneriler": ["Alkol tüketimini sınırlandırın", "Sağlıklı beslenin", "Düzenli egzersiz yapın", "İlaçları doktor kontrolünde kullanın", "Hepatit aşılarınızı yaptırın"]
            },
            "tiroid": {
                "açıklama": "Tiroid Sağlığı",
                "bilgi": "Tiroid bezi metabolizmayı düzenleyen önemli bir organdır.",
                "öneriler": ["Düzenli tiroid testi yaptırın", "İyotlu tuz kullanın", "Stresi yönetin", "Dengeli beslenin", "Doktor tavsiyelerine uyun"]
            },
            "romatizma": {
                "açıklama": "Romatizmal Hastalıklar",
                "bilgi": "Romatizma eklemleri ve bağ dokularını etkileyen hastalıklardır.",
                "öneriler": ["Düzenli egzersiz yapın", "Sağlıklı kilonuzu koruyun", "Soğuktan korunun", "Dengeli beslenin", "Doktor kontrolünde tedavi olun"]
            },
            "depresyon": {
                "açıklama": "Depresyon ve Anksiyete",
                "bilgi": "Depresyon ciddi bir ruh sağlığı sorunudur.",
                "öneriler": ["Profesyonel destek alın", "Sosyal bağlarınızı güçlendirin", "Düzenli egzersiz yapın", "Sağlıklı beslenin", "Kendinize zaman ayırın"]
            },
            "obezite": {
                "açıklama": "Obezite ile Mücadele",
                "bilgi": "Obezite birçok hastalığın temel nedenidir.",
                "öneriler": ["Dengeli beslenin", "Düzenli egzersiz yapın", "Porsiyon kontrolü yapın", "Şekerli içeceklerden kaçının", "Doktor ve diyetisyen desteği alın"]
            },
            "hamilelik": {
                "açıklama": "Hamilelik ve Doğum Sonrası",
                "bilgi": "Hamilelik dönemi özel bakım ve dikkat gerektirir.",
                "öneriler": ["Düzenli doktor kontrollerine gidin", "Dengeli beslenin", "Hafif egzersizler yapın", "Yeterli dinlenin", "Stresten uzak durun"]
            },
            "bebek sağlığı": {
                "açıklama": "Bebek ve Çocuk Sağlığı",
                "bilgi": "Bebek ve çocukların sağlıklı gelişimi için özen gösterilmelidir.",
                "öneriler": ["Düzenli doktor kontrolleri yaptırın", "Aşı takvimine uyun", "Sağlıklı beslenme alışkanlıkları kazandırın", "Hijyene dikkat edin", "Güvenli bir ortam sağlayın"]
            },
            "yaşlılık": {
                "açıklama": "Yaşlılık ve Sağlıklı Yaşlanma",
                "bilgi": "Yaşlılık döneminde sağlıklı kalmak için özel önlemler alınmalıdır.",
                "öneriler": ["Düzenli check-up yaptırın", "Dengeli beslenin", "Hafif egzersizler yapın", "Sosyal aktivitelere katılın", "Zihinsel aktivitelerle meşgul olun"]
            }
        }
        
        print(f"🎯 Varsayılan verilerle {len(tum_konular)} konu yüklendi")
        return tum_konular

    def _saglik_cevabi_olustur(self, konu):
        """Sağlık konusu için detaylı cevap oluşturur"""
        if konu not in self.saglik_bilgileri:
            return None
        
        bilgi = self.saglik_bilgileri[konu]
        cevap = f"🏥 **{konu.upper()}**\n\n"
        cevap += f"📋 **Açıklama:** {bilgi['açıklama']}\n\n"
        cevap += f"ℹ️ **Detaylı Bilgi:** {bilgi['bilgi']}\n\n"
        
        if 'öneriler' in bilgi and bilgi['öneriler']:
            cevap += "💡 **Öneriler:**\n"
            for i, oneri in enumerate(bilgi['öneriler'], 1):
                cevap += f"   {i}. {oneri}\n"
        
        cevap += "\n⚠️ **Not:** Bu bilgi genel tavsiyedir. Ciddi sağlık sorunlarında mutlaka doktora başvurun."
        return cevap

    def cevap_ver(self, soru):
        soru = soru.lower().strip()
        
        # Özel durumlar için hızlı cevaplar
        if soru in ['merhaba', 'selam', 'hi', 'hello']:
            return f"👋 **Merhaba! Medicode Asistan'a hoş geldiniz!**\n\n🏥 Sağlıkla ilgili nasıl yardımcı olabilirim?\n\n{len(self.saglik_bilgileri)} farklı konuda size rehberlik edebilirim.\n'**konular**' yazarak tüm konuları görebilirsiniz."
        
        if soru in ['teşekkür', 'teşekkürler', 'teşekkür ederim', 'sağ ol']:
            return "😊 **Rica ederim!**\n\nBaşka bir sağlık sorunuz var mı?"
        
        if soru in ['görüşürüz', 'hoşça kal', 'bye', 'çıkış']:
            return "🌟 **Görüşmek üzere!**\n\nSağlıklı günler dilerim! 🏥"

        if soru in ['konular', 'yardım', 'help', 'liste', 'ne sorabilirim']:
            return self._konulari_goster_gui()

        # Sağlık konularını kontrol et
        for konu in self.saglik_bilgileri.keys():
            if konu in soru:
                cevap = self._saglik_cevabi_olustur(konu)
                if cevap:
                    return cevap

        # Model kullanılamıyorsa basit cevap ver
        if self.model is None or self.tokenizer is None:
            return f"🤖 **AI modeli şu anda kullanılamıyor.**\n\nAncak {len(self.saglik_bilgileri)} farklı konuda size yardımcı olabilirim:\n\n" + self._konulari_goster_gui()

        # Model ile cevap üret
        try:
            input_text = f"S: {soru}\nC:"
            inputs = self.tokenizer.encode(input_text, return_tensors="pt").to(self.model.device)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=len(inputs[0]) + 150,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.9,
                    repetition_penalty=1.2,
                    pad_token_id=self.tokenizer.eos_token_id,
                    no_repeat_ngram_size=2,
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            if "C:" in response:
                cevap = response.split("C:")[-1].strip()
            else:
                cevap = response.replace(input_text, "").strip()
            
            # Cevabı iyileştir
            if len(cevap) < 5:
                cevap = f"🤔 **Sağlıkla ilgili size nasıl yardımcı olabilirim?**\n\n{len(self.saglik_bilgileri)} farklı konuda bilgi verebilirim. 'konular' yazarak listeleyebilirsiniz."
                
            return cevap + "\n\n💡 **Not:** Daha detaylı bilgi için doktorunuza danışın."
            
        except Exception as e:
            return f"❌ **Şu anda cevap veremiyorum.**\n\nLütfen daha sonra tekrar deneyin.\n\nHata: {str(e)}"

    def _konulari_goster_gui(self):
        if not self.saglik_bilgileri:
            return "❌ **Sağlık bilgileri yüklenemedi!**"
        
        mesaj = f"🏥 **YARDIMCI OLABİLECEĞİM KONULAR** ({len(self.saglik_bilgileri)} konu)\n\n"
        mesaj += "─────────────────────────────────────\n\n"
        
        # Konuları alfabetik sırala
        sirali_konular = sorted(self.saglik_bilgileri.items())
        
        for i, (konu, bilgi) in enumerate(sirali_konular, 1):
            mesaj += f"{i:2d}. 🔹 **{konu.upper()}**\n"
            mesaj += f"    📖 {bilgi['açıklama']}\n"
            mesaj += f"    💡 Detaylı bilgi için: '{konu}' yazın\n\n"
        
        mesaj += "─────────────────────────────────────\n\n"
        mesaj += "💡 **İpucu:** Bir konu hakkında bilgi almak için konu adını yazın.\n"
        mesaj += "   Örneğin: '**bağışıklık**' veya '**soğuk algınlığı**'"
        
        return mesaj

# ------------------- GELİŞMİŞ GUI SINIFLARI -------------------
class AnimatedButton(QPushButton):
    def __init__(self, text, icon=""):
        super().__init__(text)
        self.setCursor(Qt.PointingHandCursor)
        self._animation = QPropertyAnimation(self, b"geometry")
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QEasingCurve.OutCubic)
        
        self.normal_style = """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1976d2, stop:1 #1565c0);
                color: white;
                border-radius: 20px;
                padding: 15px 30px;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #0d47a1;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #42a5f5, stop:1 #1e88e5);
                border: 2px solid #1976d2;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0d47a1, stop:1 #1565c0);
            }
        """
        
        self.setStyleSheet(self.normal_style)

    def enterEvent(self, event):
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(QRect(self.x()-2, self.y()-2, self.width()+4, self.height()+4))
        self._animation.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(QRect(self.x()+2, self.y()+2, self.width()-4, self.height()-4))
        self._animation.start()
        super().leaveEvent(event)

class ModernLineEdit(QLineEdit):
    def __init__(self, placeholder):
        super().__init__()
        self.setFont(QFont("Segoe UI", 14))
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(55)
        self.setStyleSheet("""
            QLineEdit {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
                border: 3px solid #dee2e6;
                border-radius: 25px;
                padding: 15px 25px;
                color: #212529;
                font-size: 16px;
                selection-background-color: #42a5f5;
            }
            QLineEdit:focus {
                border: 3px solid #42a5f5;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
            }
            QLineEdit:hover {
                border: 3px solid #adb5bd;
            }
        """)

class KonuKarti(QFrame):
    def __init__(self, konu_adi, aciklama, renk, parent=None):
        super().__init__(parent)
        self.konu_adi = konu_adi
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(100)
        
        # Renk gradientleri
        gradients = {
            "mavi": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2196F3, stop:1 #1976D2)",
            "yesil": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4CAF50, stop:1 #388E3C)",
            "turuncu": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #FF9800, stop:1 #F57C00)",
            "mor": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #9C27B0, stop:1 #7B1FA2)",
            "kirmizi": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #FF5252, stop:1 #D32F2F)",
            "turkuaz": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #26C6DA, stop:1 #00ACC1)"
        }
        
        self.setStyleSheet(f"""
            KonuKarti {{
                background: {gradients[renk]};
                border-radius: 20px;
                padding: 20px;
                margin: 5px;
            }}
            QLabel {{
                background: transparent;
                color: white;
                font-weight: bold;
            }}
        """)
        
        layout = QVBoxLayout()
        
        # Konu başlığı
        baslik = QLabel(konu_adi.upper())
        baslik.setFont(QFont("Segoe UI", 14, QFont.Bold))
        baslik.setStyleSheet("color: white; font-size: 16px;")
        
        # Açıklama
        desc = QLabel(aciklama)
        desc.setFont(QFont("Segoe UI", 10))
        desc.setStyleSheet("color: rgba(255,255,255,0.9); font-size: 12px;")
        desc.setWordWrap(True)
        
        layout.addWidget(baslik)
        layout.addWidget(desc)
        self.setLayout(layout)

    def mousePressEvent(self, event):
        # Ana pencereye konu bilgisini ilet
        main_window = self.window()
        if hasattr(main_window, 'konu_tiklandi'):
            main_window.konu_tiklandi(self.konu_adi)
        super().mousePressEvent(event)

class KonularDialog(QDialog):
    def __init__(self, saglik_bilgileri, parent=None):
        super().__init__(parent)
        self.saglik_bilgileri = saglik_bilgileri
        self.parent_window = parent
        self.setWindowTitle(f"🏥 Sağlık Konuları ({len(saglik_bilgileri)} konu)")
        self.setFixedSize(1000, 800)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
        """)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Başlık
        baslik = QLabel(f"🏥 SAĞLIK KONULARI ({len(self.saglik_bilgileri)} KONU)")
        baslik.setFont(QFont("Segoe UI", 20, QFont.Bold))
        baslik.setStyleSheet("color: #1976D2; padding: 15px;")
        baslik.setAlignment(Qt.AlignCenter)
        layout.addWidget(baslik)

        # Açıklama
        aciklama = QLabel("💡 Bir konuya tıklayarak detaylı bilgi alabilirsiniz")
        aciklama.setFont(QFont("Segoe UI", 12))
        aciklama.setStyleSheet("color: #666; padding: 5px;")
        aciklama.setAlignment(Qt.AlignCenter)
        layout.addWidget(aciklama)

        # Scroll alanı
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #f1f3f4;
                width: 15px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #c2c7cb;
                border-radius: 7px;
                min-height: 20px;
            }
        """)

        # Grid layout for cards - 3 sütun
        container = QWidget()
        grid_layout = QGridLayout(container)
        grid_layout.setVerticalSpacing(10)
        grid_layout.setHorizontalSpacing(10)
        
        renkler = ["mavi", "yesil", "turuncu", "mor", "kirmizi", "turkuaz"]
        
        # Konuları alfabetik sırala
        sirali_konular = sorted(self.saglik_bilgileri.items())
        
        for i, (konu, bilgi) in enumerate(sirali_konular):
            row = i // 3  # 3 sütun
            col = i % 3
            renk = renkler[i % len(renkler)]
            
            kart = KonuKarti(konu, bilgi['açıklama'], renk, self)
            grid_layout.addWidget(kart, row, col)

        scroll.setWidget(container)
        layout.addWidget(scroll)

        self.setLayout(layout)

    def konu_tiklandi(self, konu_adi):
        """Konu kartı tıklandığında çağrılır"""
        if self.parent_window and hasattr(self.parent_window, 'input_box'):
            self.parent_window.input_box.setText(konu_adi)
            self.parent_window.gonder()
        self.close()

class LocationDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📍 Konum Seçin")
        self.setFixedSize(400, 200)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
            QComboBox {
                padding: 10px;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                background: white;
                font-size: 14px;
            }
        """)
        layout = QFormLayout()
        
        self.il_combo = QComboBox()
        self.il_combo.addItems(["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya"])
        self.ilce_combo = QComboBox()
        self.il_combo.currentTextChanged.connect(self.ilce_guncelle)
        self.ilce_guncelle(self.il_combo.currentText())
        layout.addRow("🏙️ İl:", self.il_combo)
        layout.addRow("🏘️ İlçe:", self.ilce_combo)
        
        self.ok_button = AnimatedButton("📍 Nöbetçi Eczane Ara")
        self.ok_button.clicked.connect(self.accept)
        layout.addRow(self.ok_button)
        self.setLayout(layout)
    
    def ilce_guncelle(self, il):
        ilceler = {
            "İstanbul": ["Kadıköy", "Beşiktaş", "Bakırköy", "Şişli", "Üsküdar"],
            "Ankara": ["Çankaya", "Keçiören", "Mamak", "Yenimahalle", "Altındağ"],
            "İzmir": ["Konak", "Bornova", "Karşıyaka", "Buca", "Bayraklı"],
            "Bursa": ["Osmangazi", "Nilüfer", "Yıldırım", "Gemlik", "İnegöl"],
            "Antalya": ["Muratpaşa", "Kepez", "Konyaaltı", "Alanya", "Manavgat"]
        }
        self.ilce_combo.clear()
        self.ilce_combo.addItems(ilceler.get(il, []))

class AdvancedSaglikAsistani(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🏥 Medicode Asistan")
        self.resize(1200, 800)
        self.tema_acik = True
        self.mesajlar = []
        self.motivasyon_index = 0
        self.motivasyonlar = [
            "🌟 Küçük adımlar büyük değişimlere yol açar!",
            "💪 Kendine iyi bakmak bir önceliktir.",
            "🌿 Bugün bedenine ve ruhuna şefkatle yaklaş.",
            "🏃 Sağlıklı seçimler seni güçlendirir.",
            "🌅 Her nefes yeni bir başlangıçtır.",
            "🍎 Sağlık, hayatın en değerli hazinesidir.",
            "😊 Pozitif düşünceler iyileşmeyi hızlandırır."
        ]
        
        # Medicode Asistan'ı başlat
        self.asistan = MedicodeAsistan()
        
        self.arayuz_olustur()
        self.tema_degistir()
        self.timer = QTimer()
        self.timer.timeout.connect(self.motivasyon_degistir)
        self.timer.start(8000)

    def arayuz_olustur(self):
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # Üst bar
        ust_bar = QHBoxLayout()
        
        # Tema butonu
        self.tema_buton = AnimatedButton("", "🌞")
        self.tema_buton.setFixedSize(60, 60)
        self.tema_buton.setFont(QFont("Arial", 20))
        self.tema_buton.clicked.connect(self.tema_degistir)
        
        # Başlık
        self.baslik = QLabel("🏥 Medicode Asistan")
        self.baslik.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.baslik.setAlignment(Qt.AlignCenter)
        
        # Çıkış butonu
        self.cikis_buton = AnimatedButton("", "✖")
        self.cikis_buton.setFixedSize(60, 60)
        self.cikis_buton.setFont(QFont("Arial", 18, QFont.Bold))
        self.cikis_buton.clicked.connect(self.close)
        
        ust_bar.addWidget(self.tema_buton)
        ust_bar.addWidget(self.baslik)
        ust_bar.addWidget(self.cikis_buton)
        self.main_layout.addLayout(ust_bar)

        # Motivasyon
        self.motivasyon_label = QLabel(random.choice(self.motivasyonlar))
        self.motivasyon_label.setAlignment(Qt.AlignCenter)
        self.motivasyon_label.setFont(QFont("Segoe UI", 18, QFont.StyleItalic))
        self.motivasyon_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #E3F2FD, stop:1 #F3E5F5);
                border-radius: 15px;
                padding: 15px;
                color: #5E35B1;
            }
        """)
        self.main_layout.addWidget(self.motivasyon_label)

        # Chat alanı - Daha büyük yazı fontu
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setFont(QFont("Segoe UI", 16))
        self.chat_area.setStyleSheet("""
            QTextEdit {
                background: white;
                border-radius: 20px;
                padding: 25px;
                border: 3px solid #E3F2FD;
                line-height: 1.8;
            }
        """)
        self.main_layout.addWidget(self.chat_area, stretch=4)

        # Hızlı aksiyon butonları
        aksiyon_layout = QHBoxLayout()
        
        aksiyon_butonlari = [
            ("📚 Konular", self.konulari_ac),
            ("💊 Nöbetçi Eczaneler", self.nobetci_eczane_bul),
            ("📅 Takvim", self.takvim_goster),
            ("💾 Kaydet", self.sohbet_kaydet),
            ("🔄 Temizle", self.sohbet_temizle)
        ]
        
        for text, slot in aksiyon_butonlari:
            buton = AnimatedButton(text)
            buton.setMinimumHeight(50)
            buton.clicked.connect(slot)
            aksiyon_layout.addWidget(buton)

        self.main_layout.addLayout(aksiyon_layout)

        # Input alanı
        input_layout = QHBoxLayout()
        self.input_box = ModernLineEdit("💭 Sağlıkla ilgili sorunuzu yazın...")
        self.input_box.returnPressed.connect(self.gonder)
        
        self.send_button = AnimatedButton("📤 Gönder")
        self.send_button.setMinimumHeight(55)
        self.send_button.setFixedWidth(150)
        self.send_button.clicked.connect(self.gonder)
        
        input_layout.addWidget(self.input_box)
        input_layout.addWidget(self.send_button)
        self.main_layout.addLayout(input_layout)

        self.setLayout(self.main_layout)
        
        # Hoş geldin mesajı
        konu_sayisi = len(self.asistan.saglik_bilgileri)
        self.chat_yaz("Asistan", f"""
👋 **Merhaba! Medicode Asistan'a hoş geldiniz!**

🏥 **Benimle şunları yapabilirsiniz:**
• {konu_sayisi} farklı sağlık konusunda bilgi almak
• Belirtiler hakkında soru sormak  
• Sağlıklı yaşam önerileri almak
• Nöbetçi eczaneleri internette aramak

💡 **Hızlı erişim için:**
• '**konular**' yazın veya 📚 butonuna tıklayın
• '**nöbetçi eczane**' yazın veya 💊 butonuna tıklayın

**Nasıl yardımcı olabilirim?** 😊
        """)

    def konu_tiklandi(self, konu_adi):
        """Konu kartı tıklandığında çağrılır"""
        self.input_box.setText(konu_adi)
        self.gonder()

    def motivasyon_degistir(self):
        self.motivasyon_index = (self.motivasyon_index + 1) % len(self.motivasyonlar)
        self.motivasyon_label.setText(self.motivasyonlar[self.motivasyon_index])

    def chat_yaz(self, kim, mesaj):
        self.mesajlar.append((kim, mesaj))
        self.chat_guncelle()

    @staticmethod
    def _html_yap(mesaj):
        """Düz metni güvenli HTML'e çevirir; **metin** kalın yazılır"""
        metin = html.escape(mesaj.strip())
        metin = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", metin)
        return metin.replace("\n", "<br>")

    def chat_guncelle(self):
        # Tek seferde kurulur; append() önceki mesajın rengini sonrakine taşıyor
        parcalar = []
        
        for kim, mesaj in self.mesajlar:
            if kim == "Sen":
                # Kullanıcı mesajları - MAVİ ve BEYAZ
                parcalar.append(f"""
<div style='
    background-color: #1976D2;
    color: white; 
    padding: 20px 25px; 
    border-radius: 25px 25px 5px 25px; 
    margin: 15px 0px 15px 150px;
    font-size: 18px;
    line-height: 1.8;
    font-family: "Segoe UI", Arial, sans-serif;
'>
<strong>👤 Siz:</strong><br>
{self._html_yap(mesaj)}
</div>
                """)
            else:
                # Asistan mesajları - BEYAZ ARKAPLAN, SİYAH YAZI
                parcalar.append(f"""
<div style='
    background: white;
    color: #2c3e50; 
    padding: 20px 25px; 
    border-radius: 25px 25px 25px 5px; 
    margin: 15px 150px 15px 0px;
    font-size: 18px;
    line-height: 1.8;
    font-family: "Segoe UI", Arial, sans-serif;
    border: 2px solid #E3F2FD;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
'>
<strong>🤖 Medicode:</strong><br>
{self._html_yap(mesaj)}
</div>
                """)
        
        self.chat_area.setHtml("".join(parcalar))
        
        # En son mesaja scroll yap
        self.chat_area.verticalScrollBar().setValue(
            self.chat_area.verticalScrollBar().maximum()
        )

    def konulari_ac(self):
        if self.asistan.saglik_bilgileri:
            dialog = KonularDialog(self.asistan.saglik_bilgileri, self)
            dialog.exec_()
        else:
            self.chat_yaz("Asistan", "❌ **Konu listesi yüklenemedi!**")

    def gonder(self):
        mesaj = self.input_box.text().strip()
        if not mesaj:
            return
        
        self.chat_yaz("Sen", mesaj)
        self.input_box.clear()
        
        if "nöbetçi" in mesaj.lower() or "eczane" in mesaj.lower():
            self.nobetci_eczane_bul()
            return
        
        # Medicode Asistan ile cevap al
        try:
            yanit = self.asistan.cevap_ver(mesaj)
        except Exception as e:
            yanit = f"❌ **Üzgünüm, şu anda yanıt veremiyorum.**\n\nHata: {str(e)}"
        
        self.chat_yaz("Asistan", yanit)

    def sohbet_kaydet(self):
        dosya, _ = QFileDialog.getSaveFileName(
            self, 
            "💾 Sohbeti Kaydet", 
            f"medicode_sohbet_{random.randint(1000,9999)}.txt", 
            "Metin Dosyası (*.txt)"
        )
        if dosya:
            with open(dosya, "w", encoding="utf-8") as f:
                f.write("🏥 MEDICODE ASİSTAN SOHBET KAYDI\n")
                f.write("=" * 50 + "\n\n")
                for kim, mesaj in self.mesajlar:
                    f.write(f"{kim}: {mesaj}\n\n")

    def sohbet_temizle(self):
        self.mesajlar.clear()
        self.chat_area.clear()
        self.chat_yaz("Asistan", "🗑️ **Sohbet temizlendi!**\n\nYeni bir soru sorabilirsiniz. 😊")

    def tema_degistir(self):
        self.tema_acik = not self.tema_acik
        if not self.tema_acik:
            # Koyu tema
            self.setStyleSheet("""
                QWidget {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #1a1a2e, stop:1 #16213e);
                    color: #e2e2e2;
                }
            """)
            self.motivasyon_label.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #2c3e50, stop:1 #34495e);
                    border-radius: 15px;
                    padding: 15px;
                    color: #ecf0f1;
                }
            """)
            self.chat_area.setStyleSheet("""
                QTextEdit {
                    background: #2c3e50;
                    border-radius: 20px;
                    padding: 25px;
                    border: 3px solid #34495e;
                    color: #ecf0f1;
                    font-size: 16px;
                }
            """)
            self.tema_buton.setText("🌙")
        else:
            # Açık tema
            self.setStyleSheet("""
                QWidget {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #f8f9fa, stop:1 #e9ecef);
                    color: #212529;
                }
            """)
            self.motivasyon_label.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #E3F2FD, stop:1 #F3E5F5);
                    border-radius: 15px;
                    padding: 15px;
                    color: #5E35B1;
                }
            """)
            self.chat_area.setStyleSheet("""
                QTextEdit {
                    background: white;
                    border-radius: 20px;
                    padding: 25px;
                    border: 3px solid #E3F2FD;
                    color: #212529;
                    font-size: 16px;
                }
            """)
            self.tema_buton.setText("🌞")
        
        self.chat_guncelle()

    def nobetci_eczane_bul(self):
        dialog = LocationDialog()
        if dialog.exec():
            il = dialog.il_combo.currentText()
            ilce = dialog.ilce_combo.currentText()
            self.chat_yaz("Sen", f"📍 {il} / {ilce} bölgesindeki nöbetçi eczaneleri göster")
            
            # Nöbet listesi her gün değişir; uygulama liste tutmaz, güncel aramayı tarayıcıda açar
            url = QUrl("https://www.google.com/search")
            sorgu = QUrlQuery()
            sorgu.addQueryItem("q", f"{il} {ilce} nöbetçi eczane")
            url.setQuery(sorgu)
            acildi = QDesktopServices.openUrl(url)
            
            if acildi:
                mesaj = f"🏥 **{il} / {ilce}** için nöbetçi eczane araması tarayıcınızda açıldı.\n\n"
            else:
                mesaj = f"❌ Tarayıcı açılamadı. İnternette '{il} {ilce} nöbetçi eczane' diye arayın.\n\n"
            mesaj += "💡 **Not:** Gitmeden önce eczaneyi telefonla arayıp nöbetçi olduğunu doğrulayın.\n"
            mesaj += "📞 **Acil durumlarda:** 112"
            
            self.chat_yaz("Asistan", mesaj)

    def takvim_goster(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("📅 Takvim")
        dialog.setFixedSize(500, 400)
        dialog.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
        """)
        layout = QVBoxLayout()
        
        baslik = QLabel("📅 RANDEVU TAKVİMİ")
        baslik.setFont(QFont("Segoe UI", 20, QFont.Bold))
        baslik.setAlignment(Qt.AlignCenter)
        baslik.setStyleSheet("color: #1976D2; padding: 20px;")
        
        calendar = QCalendarWidget()
        calendar.setStyleSheet("""
            QCalendarWidget {
                background: white;
                border-radius: 15px;
            }
        """)
        
        layout.addWidget(baslik)
        layout.addWidget(calendar)
        dialog.setLayout(layout)
        dialog.exec_()

# ------------------- UYGULAMA -------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Uygulama stilini ayarla
    app.setStyle('Fusion')
    
    pencere = AdvancedSaglikAsistani()
    pencere.show()
    sys.exit(app.exec_())