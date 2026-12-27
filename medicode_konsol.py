# medicode_konsol.py - Medicode'un terminalde çalışan sürümü
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import os

KLASOR = os.path.dirname(os.path.abspath(__file__))
# Kendi eğittiğiniz modeli kullanmak için MEDICODE_MODEL ortam değişkenine klasör yolunu yazın
VARSAYILAN_MODEL = os.environ.get("MEDICODE_MODEL", "gorkemgoknar/gpt2-small-turkish")

class MedicodeAsistan:
    def __init__(self, model_path=VARSAYILAN_MODEL, saglik_dosyasi=os.path.join(KLASOR, "dataset.json")):
        print("🔄 Medicode Asistan yükleniyor...")
        
        # Model yükle
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(model_path)
        
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Sağlık bilgilerini yükle
        self.saglik_bilgileri = self._saglik_bilgilerini_yukle(saglik_dosyasi)
        
        print("✅ Medicode Asistan hazır!")

    def _saglik_bilgilerini_yukle(self, dosya_adi):
        """Sağlık bilgilerini JSON dosyasından yükler"""
        try:
            with open(dosya_adi, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ {dosya_adi} dosyası bulunamadı!")
            return {}
        except json.JSONDecodeError:
            print(f"❌ {dosya_adi} dosyası bozuk!")
            return {}

    def _saglik_cevabi_olustur(self, konu):
        """Sağlık konusu için detaylı cevap oluşturur"""
        if konu not in self.saglik_bilgileri:
            return None
        
        bilgi = self.saglik_bilgileri[konu]
        cevap = f"🏥 {bilgi['açıklama']}\n\n"
        cevap += f"📋 {bilgi['bilgi']}\n\n"
        
        if 'öneriler' in bilgi and bilgi['öneriler']:
            cevap += "💡 Öneriler:\n"
            for i, oneri in enumerate(bilgi['öneriler'], 1):
                cevap += f"   {i}. {oneri}\n"
        
        cevap += "\n⚠️ Not: Bu bilgi genel tavsiyedir. Ciddi sağlık sorunlarında mutlaka doktora başvurun."
        return cevap

    def cevap_ver(self, soru):
        soru = soru.lower().strip()
        
        # Özel durumlar için hızlı cevaplar
        if soru in ['merhaba', 'selam', 'hi', 'hello']:
            return "Merhaba! 🏥 Sağlıkla ilgili nasıl yardımcı olabilirim?\n'konular' yazarak yardımcı olabileceğim konuları görebilirsiniz."
        
        if soru in ['teşekkür', 'teşekkürler', 'teşekkür ederim', 'sağ ol']:
            return "Rica ederim! 😊 Başka bir sağlık sorunuz var mı?"
        
        if soru in ['görüşürüz', 'hoşça kal', 'bye', 'çıkış']:
            return "Görüşmek üzere! 🌟 Sağlıklı günler dilerim!"

        # Sağlık konularını kontrol et
        for konu in self.saglik_bilgileri.keys():
            if konu in soru:
                cevap = self._saglik_cevabi_olustur(konu)
                if cevap:
                    return cevap

        # Model ile cevap üret
        try:
            input_text = f"S: {soru}\nC:"
            inputs = self.tokenizer.encode(input_text, return_tensors="pt")
            
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=len(inputs[0]) + 100,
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
                cevap = "Sağlıkla ilgili size nasıl yardımcı olabilirim?"
                
            return cevap + "\n\n💡 Daha detaylı bilgi için doktorunuza danışın."
            
        except Exception as e:
            return f"❌ Şu anda cevap veremiyorum. Lütfen daha sonra tekrar deneyin.\nHata: {str(e)}"

    def konulari_goster(self):
        if not self.saglik_bilgileri:
            print("❌ Sağlık bilgileri yüklenemedi!")
            return
        
        print("\n🏥 Yardımcı olabileceğim konular:")
        print("=" * 50)
        for i, (konu, bilgi) in enumerate(self.saglik_bilgileri.items(), 1):
            print(f"   {i:2d}. {konu.title():<15} - {bilgi['açıklama']}")
        print("=" * 50)
        print("💡 Bir konu hakkında bilgi almak için konu adını yazın.")
        print("   Örneğin: 'bağışıklık' veya 'soğuk algınlığı'")

    def konu_detay(self, konu_adi):
        """Belirli bir konunun detaylarını gösterir"""
        konu_adi = konu_adi.lower().strip()
        
        if konu_adi in self.saglik_bilgileri:
            cevap = self._saglik_cevabi_olustur(konu_adi)
            print(f"\n{cevap}")
        else:
            print(f"❌ '{konu_adi}' konusunda bilgim bulunmuyor.")

# ASİSTANI BAŞLAT
def main():
    asistan = MedicodeAsistan()
    
    print("\n" + "="*60)
    print("🏥 MEDICODE ASİSTANA HOŞ GELDİNİZ!")
    print("="*60)
    print("Sağlıkla ilgili sorularınızı sorabilirsiniz.")
    print("'konular' - Yardımcı olabileceğim konular")
    print("'detay [konu]' - Belirli bir konunun detayları")
    print("'çıkış' - Programdan çıkış")
    print("="*60)
    
    while True:
        try:
            soru = input("\n🤔 Sorunuz: ").strip()
            
            if soru.lower() in ['çıkış', 'exit', 'quit', 'q']:
                print("\n👋 Görüşmek üzere! Sağlıklı günler dilerim! 🏥")
                break
                
            elif soru.lower() in ['konular', 'yardım', 'help', 'liste']:
                asistan.konulari_goster()
                continue
                
            elif soru.lower().startswith('detay '):
                konu = soru[6:].strip()
                asistan.konu_detay(konu)
                continue
                
            elif soru == "":
                continue
                
            cevap = asistan.cevap_ver(soru)
            print(f"\n🤖 Medicode: {cevap}")
            
        except KeyboardInterrupt:
            print("\n\n👋 Görüşmek üzere! Sağlıklı günler!")
            break
        except Exception as e:
            print(f"\n❌ Bir hata oluştu: {e}")

if __name__ == "__main__":
    main()