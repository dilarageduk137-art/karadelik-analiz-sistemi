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
    secim_sirala,
    tablo_olustur,
    tekrar_var_mi,
)
from .veritabani import Veritabani
from .yapay_zeka import dogruluk_testi


def _verileri_birlestir(csv_verileri, db_verileri):
    """CSV ve veritabanını ada göre birleştirip tekrarı önler."""
    birlesik = list(csv_verileri)
    isimler = {item.isim.casefold() for item in birlesik}
    for item in db_verileri:
        if item.isim.casefold() not in isimler:
            birlesik.append(item)
            isimler.add(item.isim.casefold())
    return birlesik


def _karadelik_sec(veriler):
    """Kullanıcıdan listedeki bir karadeliğin sıra numarasını alır."""
    if not veriler:
        print("Seçilecek karadelik bulunmuyor.")
        return None
    print(tablo_olustur(veriler))
    try:
        sira = int(input("Simüle edilecek karadeliğin sıra numarası: "))
    except ValueError:
        print("Lütfen geçerli bir tam sayı gir.")
        return None
    if sira < 1 or sira > len(veriler):
        print("Bu sıra numarası listede yok.")
        return None
    return veriler[sira - 1]


def _istatistik_yaz(veriler):
    sonuc = istatistik_hesapla(veriler)
    print(f"Toplam kayıt: {sonuc['toplam']}")
    print(f"Ortalama kütle: {sonuc['ortalama_kutle']:,.2f} Güneş kütlesi")
    print(f"Medyan kütle: {sonuc['medyan_kutle']:,.2f} Güneş kütlesi")
    if sonuc["en_kucuk_kutle"] is not None:
        print(f"En küçük kütle: {sonuc['en_kucuk_kutle']:,.2f}")
        print(f"En büyük kütle: {sonuc['en_buyuk_kutle']:,.2f}")
    print("Tür dağılımı:")
    for tur, sayi in sonuc["tur_dagilimi"].items():
        print(f"  {tur}: {sayi}")


def _listele(veriler):
    if not veriler:
        print("Gösterilecek geçerli kayıt yok.")
    else:
        print(tablo_olustur(veriler))


def _menu_goster(kayit_sayisi, atlanan_satir_sayisi):
    """Konsol menüsünü çerçeveli ve okunaklı biçimde gösterir."""
    genislik = 60
    satirlar = [
        "KARADELİK ANALİZ SİSTEMİ",
        f"Geçerli kayıt: {kayit_sayisi}  |  Atlanan CSV satırı: {atlanan_satir_sayisi}",
        "",
        "[1] Karadelikleri listele",
        "[2] Karadelikleri sırala",
        "[3] Ara / filtrele",
        "[4] İstatistikleri göster",
        "[5] Yaklaşma simülasyonu",
        "[6] Yeni karadelik kaydet",
        "[7] k-NN doğruluk testi",
        "[8] Raporu dışa aktar",
        "[0] Çıkış",
    ]

    print("\n+" + "-" * genislik + "+")
    for indeks, satir in enumerate(satirlar):
        if indeks in (1, 2):
            print("|" + "-" * genislik + "|")
        print("| " + satir.ljust(genislik - 2) + " |")
    print("+" + "-" * genislik + "+")


def _sirala(veriler):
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
    karadelik = _karadelik_sec(veriler)
    if karadelik is None:
        return
    olay_ufku = karadelik.olay_ufku_km
    print(f"{karadelik.isim} için olay ufku: {olay_ufku:,.6f} km")
    print("Cisim olay ufkuna doğru yaklaşıyor:")
    for katsayi in (3.0, 2.0, 1.5, 1.0, 0.5):
        uzaklik = katsayi * olay_ufku
        if katsayi > 1:
            print(f"  {uzaklik:,.6f} km: olay ufkunun dışında")
        elif katsayi == 1:
            print(f"  {uzaklik:,.6f} km: olay ufkuna ulaştı")
        else:
            print(f"  {uzaklik:,.6f} km: olay ufkunun içinde")
    print("Bu, uzaklığı adım adım gösteren basit bir eğitim simülasyonudur.")


def _yeni_karadelik_ekle(veriler, veritabani):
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
    veriler.append(karadelik)
    print(f"'{karadelik.isim}' kaydedildi. Türü: {karadelik.tur_belirle()}.")


def _knn_testi(veriler):
    if len(veriler) < 2:
        print("Doğruluk testi için en az iki geçerli kayıt gerekir.")
        return
    sonuc = dogruluk_testi(veriler, k=3)
    print(
        f"k-NN doğruluğu: {sonuc['dogru']}/{sonuc['toplam']} "
        f"(%{sonuc['yuzde']:.1f})"
    )
    print("Test, her kaydı sırayla eğitim listesinden çıkararak yapılır.")


def _rapor_disa_aktar(veriler, hatalar):
    sonuc = istatistik_hesapla(veriler)
    rapor_yolu = os.path.join(os.path.dirname(VARSAYILAN_CSV), "analiz_raporu.txt")
    satirlar = [
        "KARADELİK ANALİZ RAPORU",
        "=" * 24,
        f"Geçerli kayıt: {sonuc['toplam']}",
        f"Hatalı CSV satırı: {len(hatalar)}",
        f"Ortalama kütle: {sonuc['ortalama_kutle']:.2f} Güneş kütlesi",
        f"Medyan kütle: {sonuc['medyan_kutle']:.2f} Güneş kütlesi",
        "Tür dağılımı:",
    ]
    for tur, sayi in sonuc["tur_dagilimi"].items():
        satirlar.append(f"  {tur}: {sayi}")
    satirlar.extend(["", "Kayıt tablosu:", tablo_olustur(veriler), "", "CSV hataları:"])
    satirlar.extend(f"  {hata}" for hata in hatalar)

    try:
        with open(rapor_yolu, "w", encoding="utf-8") as dosya:
            dosya.write("\n".join(satirlar) + "\n")
    except OSError as hata:
        print(f"Rapor yazılamadı: {hata}")
        return
    print(f"Rapor kaydedildi: {rapor_yolu}")


def arayuzu_baslat():
    """CSV ve SQLite verilerini birleştirerek 1-8 menüsünü başlatır."""
    csv_verileri, hatalar = csv_oku()
    veritabani = Veritabani()
    veritabani.toplu_kayit_ekle(csv_verileri)
    veriler = _verileri_birlestir(csv_verileri, veritabani.verileri_oku())

    if hatalar:
        print(f"{len(hatalar)} hatalı veya tekrarlı CSV satırı atlandı.")

    secenekler = {
        "1": lambda: _listele(veriler),
        "2": lambda: _sirala(veriler),
        "3": lambda: _ara_ve_filtrele(veriler),
        "4": lambda: _istatistik_yaz(veriler),
        "5": lambda: _yaklasma_simulasyonu(veriler),
        "6": lambda: _yeni_karadelik_ekle(veriler, veritabani),
        "7": lambda: _knn_testi(veriler),
        "8": lambda: _rapor_disa_aktar(veriler, hatalar),
    }

    while True:
        _menu_goster(len(veriler), len(hatalar))
        try:
            secim = input("Seçimin [0-8]: ").strip()
        except EOFError:
            print("\nProgram sonlandırıldı.")
            return
        if secim == "0":
            print("Program sonlandırıldı.")
            return
        eylem = secenekler.get(secim)
        if eylem is None:
            print("Geçersiz seçim. 0-8 arasında bir değer gir.")
            continue
        try:
            eylem()
        except (OSError, ValueError, sqlite3.Error) as hata:
            print(f"İşlem tamamlanamadı: {hata}")
