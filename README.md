# Karadelik Analiz Sistemi

Programlama 1 dönem sonu projesi. Karadelik verilerini CSV'den okur, doğrular, sınıflandırır ve Schwarzschild olay ufkunu hesaplar.

## Gereksinimler ve çalıştırma

- Python 3.10 veya üzeri gerekir.
- Proje yalnızca Python standart kütüphanesini kullanır; `pip install` gerekmez.
- Proje klasöründe terminal açıp `python main.py` komutunu çalıştır.

## Modüller

- `src/karadelik.py`: Karadelik sınıfı, giriş doğrulaması, kütle türü ve olay ufku hesabı.
- `src/veri_islemleri.py`: CSV doğrulama, tekrar kontrolü, Selection Sort, arama, filtreleme, istatistik ve tablo.
- `src/veritabani.py`: SQLite tablosu, `INSERT OR IGNORE` ile kayıt ekleme ve kayıtları okuma.
- `src/yapay_zeka.py`: Dış paket kullanmadan k-en yakın komşu tahmini ve leave-one-out doğruluk ölçümü.
- `src/arayuz.py`: Konsol menüsü ve 1–9 arasındaki işlemler.
- `main.py`: Programın başlangıç noktası.

## Veri ve sınıflandırma

CSV başlığı `isim,kutle_gunes,uzaklik_isik_yili,galaksi` olmalıdır. Ayırıcı virgül ya da Türkçe Excel'in kullandığı noktalı virgül olabilir; boş satırlar atlanır. Örnek CSV'de 34 geçerli kayıt ve doğrulama amacıyla bilerek bırakılmış 7 hatalı/tekrarlı satır bulunur; uygulama hatalı satırları atlar ve nedenlerini bildirir, kaynak dosyayı değiştirmez. 34 geçerli kaydın kaynakları, yaklaşık değerleri ve ölçüm belirsizlikleri [veri kaynakları belgesinde](docs/VERI_KAYNAKLARI.md) açıklanmıştır.

- Yıldızsal: 100 Güneş kütlesinden az.
- Orta Kütleli: 100 ile 100.000 Güneş kütlesi arası; 100 dahildir, 100.000 dahil değildir.
- Süper Kütleli: 100.000 Güneş kütlesi ve üzeri.
- Kabul edilen en yüksek kütle: 1.000.000.000.000 Güneş kütlesi.
- Olay ufku yarıçapı: `Rs = 2GM / c²`.

## Menü

~~~text
1. Karadelikleri listele
2. Selection Sort ile sırala
3. Ad/galaksi ara veya türe göre filtrele
4. İstatistikleri göster
5. Olay ufkuna yaklaşma simülasyonu
6. Yeni karadelik kaydet (türü k-NN ile de tahmin edilir)
7. k-NN doğruluk testi
8. Metin raporu dışa aktar
9. Eklenen kaydı sil
0. Çıkış
~~~

Yeni kayıtlar `karadelikler.db` dosyasına yazılır; 9. seçenek yalnızca bu sonradan eklenen kayıtları siler, CSV'deki kayıtlara dokunmaz. Rapor `data/analiz_raporu.txt` konumuna kaydedilir. Bu iki dosya uygulama tarafından üretilir ve Git'e eklenmemelidir.

## Ekip ve görevler

Bireysel proje; tüm bölümlerin sorumlusu **Dilara Gedük**'tür.

| Modül | Kullanılan teknoloji ve yapılar |
|---|---|
| `src/karadelik.py` | Sınıf ve nesne, girdi doğrulama, Schwarzschild formülü |
| `src/veri_islemleri.py` | `csv` modülü, try/except, Selection Sort, istatistik |
| `src/veritabani.py` | SQLite (`sqlite3` modülü), SQL sorguları |
| `src/yapay_zeka.py` | Harici kütüphanesiz k-NN, leave-one-out doğruluk testi |
| `src/arayuz.py`, `main.py` | Konsol menüsü, girdi doğrulama, dosyaya rapor yazma |

## Örnek çıktı

~~~text
7 hatalı veya tekrarlı CSV satırı atlandı:
  - Satır 26: Karadeliğin adı boş olamaz.
  - Satır 27: Kütle sıfırdan büyük ve sonlu olmalıdır.
  - Satır 28: Kütle sayısal olmalıdır.
  - Satır 29: Kütle 1.000.000.000.000 Güneş kütlesini aşamaz.
  - Satır 30: 4 sütun bekleniyor, 2 sütun bulundu.
  - Satır 31: 'Cygnus X-1' tekrarlanıyor.
  - Satır 32: Uzaklık sayısal olmalıdır.

Seçimin [0-9]: 4
Toplam kayıt: 34
Ortalama kütle: 3.262.889.201,09 Güneş kütlesi
Medyan kütle: 11,80 Güneş kütlesi
En küçük kütle: 3,97
En büyük kütle: 40.700.000.000,00
Tür dağılımı:
  Yıldızsal: 21
  Orta Kütleli: 4
  Süper Kütleli: 9

Seçimin [0-9]: 7
k-NN doğruluğu: 33/34 (%97,1)
  Yanlış tahmin: M82 X-1 (gerçek: Orta Kütleli, model: Yıldızsal)
Karşılaştırma: hep en sık türü söyleyen basit tahmin 21/34 (%61,8) doğru.
~~~

## Belgeler

- [Veri kaynakları ve değer notları](docs/VERI_KAYNAKLARI.md)
- [Mimari açıklaması](docs/MIMARI.md)
- [Mimari diyagramı (SVG)](docs/karadelik_mimarisi.svg)
- [Proje raporu (PDF)](docs/karadelik_analiz_sistemi_raporu.pdf)
- [Raporun HTML kaynağı](docs/karadelik_analiz_sistemi_raporu.html)
- [Sunum (PDF)](docs/karadelik_analiz_sistemi_sunum.pdf)
