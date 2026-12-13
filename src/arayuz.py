"""Karadelik Analiz Sistemi'nin konsol menüsü."""

import os
import sqlite3

from .karadelik import Karadelik, TURLER
from .veri_islemleri import (
    VARSAYILAN_CSV,
    ara,
    csv_oku,
    filtrele,
    istatistik_hesapla,
    sayi_yaz,
    secim_sirala,
    tablo_olustur,
    tekrar_var_mi,
)
from .veritabani import Veritabani
from .yapay_zeka import dogruluk_testi, en_sik_tur_dogrulugu, tahmin_et


def _verileri_birlestir(csv_verileri, db_verileri):
    """CSV ve veritabanını ada göre birleştirip tekrarı önler."""
    birlesik = list(csv_verileri)
    isimler = set()
    for item in birlesik:
        isimler.add(item.isim.casefold())
    for item in db_verileri:
        if item.isim.casefold() not in isimler:
            birlesik.append(item)
            isimler.add(item.isim.casefold())
    return birlesik


def _karadelik_sec(veriler, islem="Simüle edilecek"):
    """Kullanıcıdan listedeki bir karadeliğin sıra numarasını alır."""
    if not veriler:
        print("Seçilecek karadelik bulunmuyor.")
        return None
    print(tablo_olustur(veriler))
    try:
        sira = int(input(f"{islem} karadeliğin sıra numarası: "))
    except ValueError:
        print("Lütfen geçerli bir tam sayı gir.")
        return None
    if sira < 1 or sira > len(veriler):
        print("Bu sıra numarası listede yok.")
        return None
    return veriler[sira - 1]


def _istatistik_yaz(veriler):
    """Kayıt sayısını, kütle istatistiklerini ve tür dağılımını yazar."""
    sonuc = istatistik_hesapla(veriler)
    ortalama = sayi_yaz(sonuc["ortalama_kutle"])
    medyan = sayi_yaz(sonuc["medyan_kutle"])
    print(f"Toplam kayıt: {sonuc['toplam']}")
    print(f"Ortalama kütle: {ortalama} Güneş kütlesi")
    print(f"Medyan kütle: {medyan} Güneş kütlesi")
    if sonuc["en_kucuk_kutle"] is not None:
        print(f"En küçük kütle: {sayi_yaz(sonuc['en_kucuk_kutle'])}")
        print(f"En büyük kütle: {sayi_yaz(sonuc['en_buyuk_kutle'])}")
    print("Tür dağılımı:")
    for tur, sayi in sonuc["tur_dagilimi"].items():
        print(f"  {tur}: {sayi}")


def _listele(veriler):
    """Kayıtları tablo olarak gösterir; liste boşsa uyarır."""
    if not veriler:
        print("Gösterilecek geçerli kayıt yok.")
    else:
        print(tablo_olustur(veriler))


def _menu_goster(kayit_sayisi, atlanan_satir_sayisi):
    """Konsol menüsünü çerçeveli ve okunaklı biçimde gösterir."""
    genislik = 60
    satirlar = [
        "KARADELİK ANALİZ SİSTEMİ",
        (
            f"Geçerli kayıt: {kayit_sayisi}  |  "
            f"Atlanan CSV satırı: {atlanan_satir_sayisi}"
        ),
        "",
        "[1] Karadelikleri listele",
        "[2] Karadelikleri sırala",
        "[3] Ara / filtrele",
        "[4] İstatistikleri göster",
        "[5] Yaklaşma simülasyonu",
        "[6] Yeni karadelik kaydet",
        "[7] k-NN doğruluk testi",
        "[8] Raporu dışa aktar",
        "[9] Eklenen kaydı sil",
        "[0] Çıkış",
    ]

    print("\n+" + "-" * genislik + "+")
    for indeks, satir in enumerate(satirlar):
        if indeks in (1, 2):
            print("|" + "-" * genislik + "|")
        print("| " + satir.ljust(genislik - 2) + " |")
    print("+" + "-" * genislik + "+")


def _sirala(veriler):
    """Seçilen alana göre Selection Sort ile sıralayıp gösterir."""
    alanlar = {
        "1": ("isim", "ada göre"),
        "2": ("kutle_gunes", "kütleye göre"),
        "3": ("uzaklik_isik_yili", "uzaklığa göre"),
        "4": ("olay_ufku_km", "olay ufkuna göre"),
    }
    print("1. Ad  2. Kütle  3. Uzaklık  4. Olay ufku")
    secim = input("Sıralama ölçütü: ").strip()
    if secim not in alanlar:
        print("Geçersiz sıralama ölçütü.")
        return
    try:
        azalan = input("Azalan sırada mı? (e/h): ").strip().casefold() == "e"
        sirali = secim_sirala(veriler, alanlar[secim][0], azalan)
        print(tablo_olustur(sirali))
    except ValueError as hata:
        print(hata)


def _ara_ve_filtrele(veriler):
    """Ada veya galaksiye göre arar ya da türe göre filtreler."""
    print("1. Ad veya galaksi ara  2. Türe göre filtrele")
    secim = input("Seçim: ").strip()
    if secim == "1":
        metin = input("Aranacak ad veya galaksi: ")
        sonuc = ara(veriler, metin)
    elif secim == "2":
        for indeks, tur in enumerate(TURLER, start=1):
            print(f"{indeks}. {tur}")
        try:
            tur_sirasi = int(input("Tür numarası: "))
            if not 1 <= tur_sirasi <= len(TURLER):
                raise ValueError
        except ValueError:
            print("Geçersiz tür seçimi.")
            return
        sonuc = filtrele(veriler, tur=TURLER[tur_sirasi - 1])
    else:
        print("Geçersiz arama seçimi.")
        return
    _listele(sonuc)


def _yaklasma_simulasyonu(veriler):
    """Bir cismin olay ufkuna yaklaşmasını uzaklık adımlarıyla gösterir."""
    karadelik = _karadelik_sec(veriler)
    if karadelik is None:
        return
    olay_ufku = karadelik.olay_ufku_km
    print(f"{karadelik.isim} için olay ufku: {sayi_yaz(olay_ufku)} km")
    print("Cisim olay ufkuna doğru yaklaşıyor:")
    for katsayi in (3.0, 2.0, 1.5, 1.0, 0.5):
        uzaklik = sayi_yaz(katsayi * olay_ufku)
        if katsayi > 1:
            print(f"  {uzaklik} km: olay ufkunun dışında")
        elif katsayi == 1:
            print(f"  {uzaklik} km: olay ufkuna ulaştı")
        else:
            print(f"  {uzaklik} km: olay ufkunun içinde")
    print("Bu, uzaklığı adım adım gösteren basit bir eğitim simülasyonudur.")


def _yeni_karadelik_ekle(veriler, veritabani):
    """Kullanıcıdan yeni kayıt alır, doğrular ve veritabanına ekler."""
    if veritabani is None:
        print("Veritabanı kullanılamadığı için yeni kayıt eklenemiyor.")
        return
    try:
        isim = input("Karadelik adı: ")
        kutle = input("Kütle (Güneş kütlesi): ")
        uzaklik = input("Uzaklık (ışık yılı): ")
        galaksi = input("Galaksi: ")
        karadelik = Karadelik(isim, kutle, uzaklik, galaksi)
    except ValueError as hata:
        print(f"Kayıt eklenmedi: {hata}")
        return

    if tekrar_var_mi(veriler, karadelik):
        print(f"'{karadelik.isim}' adlı kayıt zaten var.")
        return
    if not veritabani.kayit_ekle(karadelik):
        print("Bu kayıt veritabanında zaten bulunuyor.")
        return
    tahmin = tahmin_et(karadelik, veriler) if veriler else "yok"
    veriler.append(karadelik)
    print(f"'{karadelik.isim}' kaydedildi. Türü: {karadelik.tur_belirle()}, "
          f"k-NN tahmini: {tahmin}.")


def _eklenen_kaydi_sil(veriler, veritabani):
    """Menüden sonradan eklenen bir kaydı veritabanından ve listeden siler."""
    if veritabani is None:
        print("Veritabanı kullanılamadığı için kayıt silinemiyor.")
        return
    csv_isimleri = {item.isim.casefold() for item in csv_oku()[0]}
    eklenenler = [
        item for item in veriler if item.isim.casefold() not in csv_isimleri
    ]
    if not eklenenler:
        print("Silinecek kayıt yok; CSV'deki kayıtlar buradan silinmez.")
        return
    karadelik = _karadelik_sec(eklenenler, "Silinecek")
    if karadelik is None:
        return
    if not veritabani.kayit_sil(karadelik.isim):
        print("Bu kayıt veritabanında bulunamadı.")
        return
    veriler.remove(karadelik)
    print(f"'{karadelik.isim}' silindi.")


def _knn_testi(veriler):
    """k-NN modelinin doğruluğunu ölçer ve yanlış tahminleri gösterir."""
    if len(veriler) < 2:
        print("Doğruluk testi için en az iki geçerli kayıt gerekir.")
        return
    sonuc = dogruluk_testi(veriler, k=3)
    print(
        f"k-NN doğruluğu: {sonuc['dogru']}/{sonuc['toplam']} "
        f"(%{sayi_yaz(sonuc['yuzde'], 1)})"
    )
    for tahmin in sonuc["tahminler"]:
        if not tahmin["dogru"]:
            print(
                f"  Yanlış tahmin: {tahmin['isim']} "
                f"(gerçek: {tahmin['gercek_tur']}, "
                f"model: {tahmin['tahmin']})"
            )
    basit = en_sik_tur_dogrulugu(veriler)
    print(
        "Karşılaştırma: hep en sık türü söyleyen basit tahmin "
        f"{basit}/{sonuc['toplam']} "
        f"(%{sayi_yaz(basit * 100 / sonuc['toplam'], 1)}) doğru."
    )
    print("Test, her kaydı sırayla eğitim listesinden çıkararak yapılır.")


def _rapor_disa_aktar(veriler, hatalar):
    """İstatistikleri, tabloyu ve CSV hatalarını metin dosyasına yazar."""
    sonuc = istatistik_hesapla(veriler)
    rapor_yolu = os.path.join(
        os.path.dirname(VARSAYILAN_CSV), "analiz_raporu.txt"
    )
    satirlar = [
        "KARADELİK ANALİZ RAPORU",
        "=" * 24,
        f"Geçerli kayıt: {sonuc['toplam']}",
        f"Hatalı CSV satırı: {len(hatalar)}",
        f"Ortalama kütle: {sayi_yaz(sonuc['ortalama_kutle'])} Güneş kütlesi",
        f"Medyan kütle: {sayi_yaz(sonuc['medyan_kutle'])} Güneş kütlesi",
        "Tür dağılımı:",
    ]
    for tur, sayi in sonuc["tur_dagilimi"].items():
        satirlar.append(f"  {tur}: {sayi}")
    satirlar.extend([
        "", "Kayıt tablosu:", tablo_olustur(veriler), "", "CSV hataları:",
    ])
    for hata in hatalar:
        satirlar.append(f"  {hata}")

    try:
        with open(rapor_yolu, "w", encoding="utf-8") as dosya:
            dosya.write("\n".join(satirlar) + "\n")
    except OSError as hata:
        print(f"Rapor yazılamadı: {hata}")
        return
    print(f"Rapor kaydedildi: {rapor_yolu}")


def _veritabanini_hazirla(csv_verileri):
    """Veritabanını açıp kayıtları okur; açılamazsa None döndürür."""
    try:
        veritabani = Veritabani()
        veritabani.toplu_kayit_ekle(csv_verileri)
        return veritabani, veritabani.verileri_oku()
    except (OSError, sqlite3.Error, ValueError) as hata:
        print(f"Veritabanı açılamadı, yalnızca CSV kullanılacak: {hata}")
        return None, []


def _verileri_yukle():
    """CSV'yi okur, SQLite'a aktarır ve iki kaynağı birleştirir."""
    csv_verileri, hatalar = csv_oku()
    veritabani, db_verileri = _veritabanini_hazirla(csv_verileri)
    veriler = _verileri_birlestir(csv_verileri, db_verileri)
    if hatalar:
        print(f"{len(hatalar)} hatalı veya tekrarlı CSV satırı atlandı:")
        for hata in hatalar:
            print(f"  - {hata}")
    return veriler, hatalar, veritabani


def _secenegi_calistir(secim, veriler, hatalar, veritabani):
    """Menüde seçilen işlemi çalıştırır; geçersiz seçimde False döndürür."""
    if secim == "1":
        _listele(veriler)
    elif secim == "2":
        _sirala(veriler)
    elif secim == "3":
        _ara_ve_filtrele(veriler)
    elif secim == "4":
        _istatistik_yaz(veriler)
    elif secim == "5":
        _yaklasma_simulasyonu(veriler)
    elif secim == "6":
        _yeni_karadelik_ekle(veriler, veritabani)
    elif secim == "7":
        _knn_testi(veriler)
    elif secim == "8":
        _rapor_disa_aktar(veriler, hatalar)
    elif secim == "9":
        _eklenen_kaydi_sil(veriler, veritabani)
    else:
        return False
    return True


def arayuzu_baslat():
    """CSV ve SQLite verilerini birleştirerek 1-9 menüsünü başlatır."""
    veriler, hatalar, veritabani = _verileri_yukle()
    while True:
        _menu_goster(len(veriler), len(hatalar))
        try:
            secim = input("Seçimin [0-9]: ").strip()
        except EOFError:
            print("\nProgram sonlandırıldı.")
            return
        if secim == "0":
            print("Program sonlandırıldı.")
            return
        try:
            gecerli = _secenegi_calistir(secim, veriler, hatalar, veritabani)
        except (OSError, ValueError, sqlite3.Error) as hata:
            print(f"İşlem tamamlanamadı: {hata}")
            continue
        if not gecerli:
            print("Geçersiz seçim. 0-9 arasında bir değer gir.")
