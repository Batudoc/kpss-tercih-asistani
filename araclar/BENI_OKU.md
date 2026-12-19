# KPSS tercih asistanı: veri güncelleme araçları

Bu klasördeki programlar, ÖSYM'nin PDF dosyalarını sitenin kullandığı `veri.json` dosyasına çevirir.
Her yeni tercih döneminde (genelde Temmuz ve Aralık) bu adımları izle. Gerekli: Python 3 ve `pdfplumber` paketi (`pip install pdfplumber`); doğrulama için `pdftotext` (poppler).

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `parse.py` | Geçmiş yerleştirme sonuçlarını (en küçük / en büyük puan PDF'leri) tek tabloya çevirir: `kpss_atama_verileri.csv` |
| `parse2.py` | Yeni dönemin tercih kılavuzunu (Tablo 1-3, nitelik kodları, mezun olunan programlar, özel koşullar) `kpss_2026_2_kadrolar.json` dosyasına çevirir |
| `build.py` | İkisini birleştirip sitenin okuduğu `veri.json` dosyasını üretir |
| `verify1.py` | Kılavuz tablolarındaki her kadroyu PDF metniyle ikinci bir yöntemle karşılaştırır |
| `verify2.py` | Nitelik kodu → bölüm eşleşmelerini ikinci bir yöntemle karşılaştırır |
| `verify3.py` | Geçmiş taban puanlarını PDF metniyle satır satır karşılaştırır |
| `simtest.js` | Simülasyonu (`sim.js`) 3.000 sahte adayla bağımsız bir hesaba karşı test eder |

Not: `verify*.py` dosyalarının içindeki klasör yolları (`~/mnt/Desktop/...`) Claude'un çalışma ortamına göre yazıldı. Kendi bilgisayarında çalıştıracaksan dosyanın başındaki `B=` satırını kendi klasörünle değiştir, ör. `~/Desktop/ösym atama verileri`.

## Yeni dönem geldiğinde

1. **Geçmiş sonuçları ekle:** ÖSYM yeni bir yerleştirmenin "en küçük ve en büyük puanlar" PDF'lerini yayımladığında (Lisans, Ön Lisans, Ortaöğretim) onları `ösym atama verileri` klasörüne indir, sonra:
   `python3 parse.py "ösym atama verileri" "ösym atama verileri/kpss_atama_verileri.csv"`
   Çıktıdaki kontenjan / yerleşen toplamlarını ÖSYM'nin "sayısal bilgiler" PDF'iyle karşılaştır.
2. **Yeni kılavuzu ekle:** Yeni tercih kılavuzunun 11 PDF'ini yeni bir klasöre indir (ör. `2027-1 tercih kılavuzu`), sonra:
   `python3 parse2.py "ösym atama verileri/2027-1 tercih kılavuzu"`
3. **Siteyi üret:**
   `python3 build.py kadrolar.json kpss_atama_verileri.csv veri.json`
   `build.py` içindeki dönem listesine (`ORD`) yeni dönemi eklemeyi unutma.
4. **Doğrula:** `verify1.py`, `verify2.py`, `verify3.py` "0 sorun / 0 fark" demeli.
5. **Siteyi güncelle:** Yeni `veri.json` dosyasını GitHub deposuna (Batudoc/kpss-tercih-asistani) yükle. `index.html` içindeki "2026/2" geçen yerleri, tercih bitiş tarihini (üst bant), kontenjan ve başvuru sayılarını (`REK`, `TERCIH_YAPAN`) yeni döneme göre güncelle.
6. **Simülasyonu sıfırla:** Google tablosundaki ("KPSS 2026-2 Simulasyon Yanitlari") eski dönem kayıtlarını sil ya da yeni dönem için yeni bir form/tablo kurup `index.html` içindeki `FORM`, `ALAN`, `CSV` adreslerini değiştir.

Bu adımları Claude'a "KPSS sitesini yeni döneme güncelle" diyerek de yaptırabilirsin; bu klasörü göstermen yeterli.
