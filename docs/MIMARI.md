# Proje mimarisi

Uygulama altı Python modülünden oluşur. Program tek bir tkinter penceresinde çalışır; CSV kayıtları doğrulanır, Karadelik nesnelerine dönüştürülür ve kullanıcının bastığı düğmeye göre işlem uygulanır.

## Modüller

| Dosya | Görevi |
|---|---|
| main.py | Programı başlatır. |
| src/arayuz.py | tkinter penceresi: tablo, arama, sıralama, düğmeler, yeni kayıt formu ve sonuç alanı. |
| src/karadelik.py | Alan doğrulama, kütle türü ve Schwarzschild yarıçapı hesabı. |
| src/veri_islemleri.py | CSV, tekrar kontrolü, Selection Sort, arama, filtreleme, istatistik ve tablo. |
| src/veritabani.py | SQLite tablosu; kayıt ekleme, okuma ve silme. |
| src/yapay_zeka.py | Harici paket kullanmadan k-NN tahmini ve leave-one-out doğruluk ölçümü. |
| tests/test_temel.py | Uygulamanın parçası değildir; örnek veri, tür sınırı, Excel CSV'si ve veritabanı için otomatik testler. |

## Veri dosyaları

- data/karadelikler.csv: başlangıç veri kümesi.
- karadelikler.db: yerel SQLite kayıt dosyası; ilk çalıştırmada üretilir ve Git'e gönderilmez.
- data/analiz_raporu.txt: "Raporu kaydet" düğmesinin ürettiği rapor; Git'e gönderilmez.

## İşlem akışı

1. main.py pencereyi açar.
2. Arayüz, CSV kayıtlarını veri modülünden yükler.
3. Veri modülü satırları doğrular, tekrarları atlar ve geçerli kayıtları Karadelik nesnelerine dönüştürür.
4. Listeleme, sıralama, arama, istatistik ve k-NN işlemleri bu kayıtlar üzerinde çalışır.
5. Program düğmelere basılmasını bekler (olay güdümlü); yeni kayıtlar SQLite'a yazılır, rapor düğmesi metin dosyası üretir.

Ayrıntılar için karadelik_mimarisi.svg ve karadelik_analiz_sistemi_raporu.pdf dosyalarına bakın.
