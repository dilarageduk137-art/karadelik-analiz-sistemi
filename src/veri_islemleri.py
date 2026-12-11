"""CSV okuma, doğrulama, arama, sıralama ve istatistik işlemleri."""

import csv
import math
import os

from .karadelik import Karadelik, TURLER


PROJE_DIZINI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARSAYILAN_CSV = os.path.join(PROJE_DIZINI, "data", "karadelikler.csv")
CSV_BASLIKLARI = ["isim", "kutle_gunes", "uzaklik_isik_yili", "galaksi"]


def _satiri_karadelige_cevir(satir_no, satir, gorulen_isimler):
    """Satırı Karadelik'e çevirir; sorun varsa hata metnini döndürür."""
    if len(satir) != len(CSV_BASLIKLARI):
        return None, (
            f"Satır {satir_no}: 4 sütun bekleniyor, "
            f"{len(satir)} sütun bulundu."
        )
    try:
        karadelik = Karadelik(*satir)
    except ValueError as hata:
        return None, f"Satır {satir_no}: {hata}"
    if karadelik.isim.casefold() in gorulen_isimler:
        return None, f"Satır {satir_no}: '{karadelik.isim}' tekrarlanıyor."
    return karadelik, None


def csv_oku(dosya_yolu=VARSAYILAN_CSV):
    """CSV'den geçerli karadelikleri ve satır hatalarını ayrı döndürür."""
    karadelikler = []
    hatalar = []
    gorulen_isimler = set()

    try:
        with open(dosya_yolu, "r", newline="", encoding="utf-8-sig") as dosya:
            okuyucu = csv.reader(dosya)
            basliklar = next(okuyucu, None)
            if basliklar is None:
                return [], ["CSV dosyası boş."]
            basliklar = [baslik.strip() for baslik in basliklar]
            if basliklar != CSV_BASLIKLARI:
                return [], [
                    "CSV sütunları şu sırada olmalı: "
                    + ", ".join(CSV_BASLIKLARI)
                ]

            for satir_no, satir in enumerate(okuyucu, start=2):
                karadelik, hata = _satiri_karadelige_cevir(
                    satir_no, satir, gorulen_isimler
                )
                if hata:
                    hatalar.append(hata)
                    continue
                gorulen_isimler.add(karadelik.isim.casefold())
                karadelikler.append(karadelik)
    except (OSError, UnicodeError, csv.Error) as hata:
        return [], [f"CSV dosyası okunamadı: {hata}"]

    return karadelikler, hatalar


def tekrar_var_mi(veriler, karadelik):
    """Adı büyük/küçük harften bağımsız olarak listede var mı diye bakar."""
    aranacak_isim = karadelik.isim.casefold()
    return any(item.isim.casefold() == aranacak_isim for item in veriler)


def secim_sirala(veriler, alan="kutle_gunes", azalan=False):
    """Verileri istenen alana göre Selection Sort ile sıralar."""
    anahtarlar = {
        "isim": lambda item: item.isim.casefold(),
        "kutle_gunes": lambda item: item.kutle_gunes,
        "uzaklik_isik_yili": lambda item: item.uzaklik_isik_yili,
        "olay_ufku_km": lambda item: item.olay_ufku_km,
        "galaksi": lambda item: item.galaksi.casefold(),
        "tur": lambda item: item.tur_belirle(),
    }
    if alan not in anahtarlar:
        raise ValueError(f"Sıralama alanı desteklenmiyor: {alan}")

    sonuc = list(veriler)
    anahtar = anahtarlar[alan]
    for baslangic in range(len(sonuc) - 1):
        secilen = baslangic
        for indeks in range(baslangic + 1, len(sonuc)):
            if azalan:
                daha_uygun = anahtar(sonuc[indeks]) > anahtar(sonuc[secilen])
            else:
                daha_uygun = anahtar(sonuc[indeks]) < anahtar(sonuc[secilen])
            if daha_uygun:
                secilen = indeks
        sonuc[baslangic], sonuc[secilen] = sonuc[secilen], sonuc[baslangic]
    return sonuc


def ara(veriler, arama_metni):
    """Ad veya galaksi alanında büyük/küçük harften bağımsız arama yapar."""
    arama_metni = str(arama_metni).strip().casefold()
    if not arama_metni:
        return []
    return [
        item for item in veriler
        if arama_metni in item.isim.casefold()
        or arama_metni in item.galaksi.casefold()
    ]


def filtrele(veriler, tur=None, en_az_kutle=None, en_cok_kutle=None):
    """Tür ve isteğe bağlı kütle sınırlarına göre filtre uygular."""
    if tur is not None and tur not in TURLER:
        raise ValueError("Bilinmeyen karadelik türü.")
    sinirlar = []
    for deger, ad in (
        (en_az_kutle, "En az kütle"),
        (en_cok_kutle, "En çok kütle"),
    ):
        if deger is None:
            sinirlar.append(None)
            continue
        try:
            sayi = float(deger)
        except (TypeError, ValueError):
            raise ValueError(f"{ad} sayısal olmalıdır.") from None
        if not math.isfinite(sayi) or sayi < 0:
            raise ValueError(
                f"{ad} negatif veya sonlu olmayan bir sayı olamaz."
            )
        sinirlar.append(sayi)
    en_az_kutle, en_cok_kutle = sinirlar
    if (
        en_az_kutle is not None
        and en_cok_kutle is not None
        and en_az_kutle > en_cok_kutle
    ):
        raise ValueError("En az kütle, en çok kütleden büyük olamaz.")

    sonuc = []
    for item in veriler:
        if tur is not None and item.tur_belirle() != tur:
            continue
        if en_az_kutle is not None and item.kutle_gunes < en_az_kutle:
            continue
        if en_cok_kutle is not None and item.kutle_gunes > en_cok_kutle:
            continue
        sonuc.append(item)
    return sonuc


def istatistik_hesapla(veriler):
    """Sayı, kütle ortalaması/medyanı ve tür dağılımını döndürür."""
    sayi = len(veriler)
    dagilim = {tur: 0 for tur in TURLER}
    for item in veriler:
        dagilim[item.tur_belirle()] += 1

    if sayi == 0:
        return {
            "toplam": 0,
            "ortalama_kutle": 0.0,
            "medyan_kutle": 0.0,
            "en_kucuk_kutle": None,
            "en_buyuk_kutle": None,
            "tur_dagilimi": dagilim,
        }

    sirali_kutleler = secim_sirala(veriler, "kutle_gunes")
    orta = sayi // 2
    if sayi % 2:
        medyan = sirali_kutleler[orta].kutle_gunes
    else:
        medyan = (
            sirali_kutleler[orta - 1].kutle_gunes
            + sirali_kutleler[orta].kutle_gunes
        ) / 2

    return {
        "toplam": sayi,
        "ortalama_kutle": sum(item.kutle_gunes for item in veriler) / sayi,
        "medyan_kutle": medyan,
        "en_kucuk_kutle": sirali_kutleler[0].kutle_gunes,
        "en_buyuk_kutle": sirali_kutleler[-1].kutle_gunes,
        "tur_dagilimi": dagilim,
    }


def sayi_yaz(deger, ondalik=2):
    """Sayıları Türkçe binlik ve ondalık ayıracıyla biçimlendirir."""
    metin = f"{deger:,.{ondalik}f}"
    return metin.replace(",", "_").replace(".", ",").replace("_", ".")


def tablo_olustur(veriler):
    """Karadelikleri okunabilir, sabit genişlikli metin tablosuna çevirir."""
    basliklar = [
        "İsim", "Kütle (Güneş)", "Tür", "Uzaklık (ışık yılı)",
        "Olay ufku (km)", "Galaksi",
    ]
    satirlar = []
    for item in veriler:
        satirlar.append([
            item.isim,
            sayi_yaz(item.kutle_gunes),
            item.tur_belirle(),
            sayi_yaz(item.uzaklik_isik_yili),
            sayi_yaz(item.olay_ufku_km, 6),
            item.galaksi,
        ])

    genislikler = []
    for indeks, baslik in enumerate(basliklar):
        genislik = len(baslik)
        for satir in satirlar:
            genislik = max(genislik, len(satir[indeks]))
        genislikler.append(genislik)
    baslik_satiri = " | ".join(
        baslik.ljust(genislikler[indeks])
        for indeks, baslik in enumerate(basliklar)
    )
    ayirici = "-+-".join("-" * genislik for genislik in genislikler)
    veri_satirlari = [
        " | ".join(
            deger.ljust(genislikler[indeks])
            for indeks, deger in enumerate(satir)
        )
        for satir in satirlar
    ]
    return "\n".join([baslik_satiri, ayirici] + veri_satirlari)
