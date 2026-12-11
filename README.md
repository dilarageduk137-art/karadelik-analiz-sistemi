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
- `src/arayuz.py`: Konsol menüsü ve 1–8 arasındaki işlemler.
- `main.py`: Programın başlangıç noktası.

## Veri ve sınıflandırma

CSV başlığı `isim,kutle_gunes,uzaklik_isik_yili,galaksi` olmalıdır. Örnek CSV'de 24 geçerli kayıt ve doğrulama amacıyla bilerek bırakılmış 7 hatalı/tekrarlı satır bulunur; uygulama hatalı satırları atlar ve nedenlerini bildirir, kaynak dosyayı değiştirmez. 24 geçerli kaydın kaynakları, yaklaşık değerleri ve ölçüm belirsizlikleri [veri kaynakları belgesinde](docs/VERI_KAYNAKLARI.md) açıklanmıştır.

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
6. Yeni karadelik kaydet
7. k-NN doğruluk testi
8. Metin raporu dışa aktar
0. Çıkış
~~~

Yeni kayıtlar `karadelikler.db` dosyasına yazılır. Rapor `data/analiz_raporu.txt` konumuna kaydedilir. Bu iki dosya uygulama tarafından üretilir ve Git'e eklenmemelidir.

## Belgeler

- [Veri kaynakları ve değer notları](docs/VERI_KAYNAKLARI.md)
- [Mimari açıklaması](docs/MIMARI.md)
- [Mimari diyagramı (SVG)](docs/karadelik_mimarisi.svg)
- [Proje raporu (PDF)](docs/karadelik_analiz_sistemi_raporu.pdf)
- [Raporun düzenlenebilir HTML kaynağı](docs/karadelik_analiz_sistemi_raporu.html)
