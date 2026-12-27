# Medicode Asistan

Türkçe sağlık bilgilendirme asistanı. PyQt5 ile yazılmış bir masaüstü uygulamasıdır; 30 konuda hazır bilgi ve öneri sunar, bu konuların dışındaki sorulara Türkçe bir GPT-2 modeliyle cevap üretir.

> **Uyarı:** Medicode bir öğrenme projesidir, tıbbi cihaz ya da doktor yerine geçmez. Modelin ürettiği cevaplar yanlış veya anlamsız olabilir. Sağlık sorunlarında doktora başvurun, acil durumda **112**'yi arayın.

![Medicode Asistan ekranı](docs/ekran.png)

## Özellikler

- `dataset.json` içinden 30 sağlık konusunda bilgi ve öneriler
- Konu dışı sorular için dil modeli (`gorkemgoknar/gpt2-small-turkish`)
- Seçilen il ve ilçe için nöbetçi eczane aramasını tarayıcıda açma
- Açık ve koyu tema, takvim, sohbeti dosyaya kaydetme

## Kurulum

```sh
git clone https://github.com/KaizenZero/MediCode.git
cd MediCode
pip install -r requirements.txt
python medicode.py
```

Model ilk çalıştırmada Hugging Face'ten indirilir. Model yüklenemezse uygulama hazır konularla çalışmaya devam eder.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `medicode.py` | Masaüstü uygulaması |
| `medicode_konsol.py` | Terminalde çalışan sürüm |
| `test.py` | Bir modeli terminalden elle deneme |
| `dataset.json` | Uygulamanın kullandığı 30 konu |
| `dataset_old.json` | 421 soru-cevaplık eski veri seti; uygulama kullanmaz |

## Kendi modelini deneme

```sh
python test.py model_klasoru
```

`medicode_konsol.py` ve `test.py`, `MEDICODE_MODEL` ortam değişkenindeki modeli de kullanır.
