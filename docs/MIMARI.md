# Proje mimarisi

Uygulama altı Python modülünden oluşur. Veri akışı konsol menüsünde başlar; CSV kayıtları doğrulanır, Karadelik nesnelerine dönüştürülür ve seçilen işlem uygulanır.

## Modüller

| Dosya | Görevi |
|---|---|
| main.py | Programı başlatır. |
| src/arayuz.py | 1–8 konsol seçeneklerini ve kullanıcı girdilerini yönetir. |
| src/karadelik.py | Alan doğrulama, kütle türü ve Schwarzschild yarıçapı hesabı. |
| src/veri_islemleri.py | CSV, tekrar kontrolü, Selection Sort, arama, filtreleme, istatistik ve tablo. |
| src/veritabani.py | SQLite tablosu; kayıt ekleme ve okuma. |
| src/yapay_zeka.py | Harici paket kullanmadan k-NN tahmini ve leave-one-out doğruluk ölçümü. |

## Veri dosyaları

- data/karadelikler.csv: başlangıç veri kümesi.
- karadelikler.db: yerel SQLite kayıt dosyası; ilk çalıştırmada üretilir ve Git'e gönderilmez.
- data/analiz_raporu.txt: menüdeki dışa aktarma seçeneğinin ürettiği rapor; Git'e gönderilmez.

## İşlem akışı

1. main.py konsol menüsünü başlatır.
2. Arayüz, CSV kayıtlarını veri modülünden yükler.
3. Veri modülü satırları doğrular, tekrarları atlar ve geçerli kayıtları Karadelik nesnelerine dönüştürür.
4. Listeleme, sıralama, arama, istatistik ve k-NN işlemleri bu kayıtlar üzerinde çalışır.
5. Yeni kayıtlar SQLite'a yazılır; rapor seçeneği metin dosyası üretir.

Ayrıntılar için karadelik_mimarisi.svg ve karadelik_analiz_sistemi_raporu.pdf dosyalarına bakın.
