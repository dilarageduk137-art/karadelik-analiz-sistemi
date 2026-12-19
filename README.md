# Karadelik Analiz Sistemi

Programlama 1 dönem sonu projesi. Karadelik verilerini CSV'den okur, doğrular, sınıflandırır ve Schwarzschild olay ufkunu hesaplar. Bütün işlemler tek bir pencereden yapılır.

![Karadelik Analiz Sistemi penceresi](docs/pencere.png)

## Gereksinimler ve çalıştırma

- Python 3.10 veya üzeri gerekir.
- Proje yalnızca Python standart kütüphanesini kullanır; `pip install` gerekmez.
- Pencere için `tkinter` kullanılır; Windows ve macOS'taki Python kurulumunda hazır gelir, bazı Linux dağıtımlarında `python3-tk` paketi gerekir.
- Proje klasöründe terminal açıp `python main.py` komutunu çalıştır; program penceresi açılır.
- Otomatik testler için aynı klasörde `python -m unittest` komutunu çalıştır (4 test).

## Modüller

- `src/karadelik.py`: Karadelik sınıfı, giriş doğrulaması, kütle türü ve olay ufku hesabı.
- `src/veri_islemleri.py`: CSV doğrulama, tekrar kontrolü, Selection Sort, arama, filtreleme, istatistik ve tablo.
- `src/veritabani.py`: SQLite tablosu, `INSERT OR IGNORE` ile kayıt ekleme, kayıtları okuma ve silme.
- `src/yapay_zeka.py`: Dış paket kullanmadan k-en yakın komşu tahmini ve leave-one-out doğruluk ölçümü.
- `src/arayuz.py`: tkinter penceresi; tablo, arama, sıralama, işlem düğmeleri ve yeni kayıt formu.
- `main.py`: Programın başlangıç noktası.
- `tests/test_temel.py`: Örnek veri, tür sınırı, Excel CSV'si ve veritabanı için otomatik testler.

## Veri ve sınıflandırma

CSV başlığı `isim,kutle_gunes,uzaklik_isik_yili,galaksi` olmalıdır. Ayırıcı virgül ya da Türkçe Excel'in kullandığı noktalı virgül olabilir; dosya UTF-8 ya da Excel'in Windows-1254 kodlamasıyla kaydedilmiş olabilir; boş satırlar atlanır. Örnek CSV'de 40 geçerli kayıt ve doğrulama amacıyla bilerek bırakılmış 7 hatalı/tekrarlı satır bulunur; uygulama hatalı satırları atlar ve nedenlerini bildirir, kaynak dosyayı değiştirmez. 40 geçerli kaydın kaynakları, yaklaşık değerleri ve ölçüm belirsizlikleri [veri kaynakları belgesinde](docs/VERI_KAYNAKLARI.md) açıklanmıştır.

- Yıldızsal: 100 Güneş kütlesinden az.
- Orta Kütleli: 100 ile 100.000 Güneş kütlesi arası; 100 dahildir, 100.000 dahil değildir.
- Süper Kütleli: 100.000 Güneş kütlesi ve üzeri.
- Kabul edilen en yüksek kütle: 1.000.000.000.000 Güneş kütlesi.
- Olay ufku yarıçapı: `Rs = 2GM / c²`.

## Pencere

- **Üst çubuk:** ad veya galaksiye göre arama, türe göre filtre (`Ara / filtrele`); alan seçip `Azalan` kutusuyla Selection Sort sıralaması (`Sırala`).
- **Tablo:** kayıtlar sıra numarasıyla listelenir; simülasyon ve silme için satır tablodan seçilir.
- **Düğmeler:** `İstatistik`, `k-NN testi`, `Yaklaşma simülasyonu` (seçili karadelik; olay ufku Everest, Dünya, Güneş ya da Dünya–Güneş uzaklığıyla kıyaslanır), `Seçili kaydı sil`, `Raporu kaydet`.
- **Yeni karadelik formu:** ad, kütle, uzaklık ve galaksi girilip `Kaydet` düğmesine basılır; türü k-NN ile de tahmin edilir. Sayılar noktasız yazılır, ondalık için virgül kullanılır (50000, 12,5). Hatalı girişte uyarı penceresi açılır, program kapanmaz.
- **Sonuç alanı ve durum satırı:** işlemlerin çıktısı ve gösterilen/geçerli/atlanan kayıt sayıları.

Formdan eklenen yeni kayıtlar `karadelikler.db` dosyasına yazılır; CSV kayıtları veritabanına kopyalanmaz, kurallara artık uymayan eski bir kayıt açılışta atlanır. `Seçili kaydı sil` düğmesi yalnızca bu sonradan eklenen kayıtları siler, CSV'deki kayıtlara dokunmaz. Rapor `data/analiz_raporu.txt` konumuna kaydedilir. Bu iki dosya uygulama tarafından üretilir ve Git'e eklenmemelidir.

## Ekip ve görevler

Bireysel proje; tüm bölümlerin sorumlusu **Dilara Gedük**'tür.

| Modül | Kullanılan teknoloji ve yapılar |
|---|---|
| `src/karadelik.py` | Sınıf ve nesne, girdi doğrulama, Schwarzschild formülü |
| `src/veri_islemleri.py` | `csv` modülü, try/except, Selection Sort, istatistik |
| `src/veritabani.py` | SQLite (`sqlite3` modülü), SQL sorguları |
| `src/yapay_zeka.py` | Harici kütüphanesiz k-NN, leave-one-out doğruluk testi |
| `src/arayuz.py`, `main.py` | tkinter penceresi (`ttk.Treeview` tablo, düğmeler, form), `messagebox` uyarıları, dosyaya rapor yazma |

## Örnek çıktı

Pencerenin sonuç alanında görünen metinler:

~~~text
7 hatalı CSV satırı atlandı:
  - Satır 26: Karadeliğin adı boş olamaz.
  - Satır 27: Kütle sıfırdan büyük ve sonlu olmalıdır.
  - Satır 28: Kütle sayısal olmalıdır.
  - Satır 29: Kütle 1.000.000.000.000 Güneş kütlesini aşamaz.
  - Satır 30: 4 sütun bekleniyor, 2 sütun bulundu.
  - Satır 31: 'Cygnus X-1' tekrarlanıyor.
  - Satır 32: Uzaklık sayısal olmalıdır.

[İstatistik]
Toplam kayıt: 40
Ortalama kütle: 2.773.455.827,87 Güneş kütlesi
Medyan kütle: 17,82 Güneş kütlesi
En küçük kütle: 3,97
En büyük kütle: 40.700.000.000,00
Tür dağılımı:
  Yıldızsal: 25
  Orta Kütleli: 6
  Süper Kütleli: 9

[k-NN testi]
k-NN doğruluğu: 38/40 (%95,0)
  Yanlış tahmin: NGC 1313 X-1 (gerçek: Orta Kütleli, model: Yıldızsal)
  Yanlış tahmin: NGC 5408 X-1 (gerçek: Orta Kütleli, model: Yıldızsal)
Karşılaştırma: hep en sık türü söyleyen basit tahmin 25/40 (%62,5) doğru.
Test, her kaydı sırayla eğitimden çıkararak yapılır.
~~~

## Belgeler

- [Proje raporu (PDF)](docs/karadelik_analiz_sistemi_raporu.pdf)
- [Sunum (PDF)](docs/karadelik_analiz_sistemi_sunum.pdf)
- [Veri kaynakları ve değer notları](docs/VERI_KAYNAKLARI.md)
- [Mimari açıklaması](docs/MIMARI.md)
- [Mimari diyagramı (SVG)](docs/karadelik_mimarisi.svg)
