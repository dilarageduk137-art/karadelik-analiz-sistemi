"""CSV okuma, doğrulama, arama, sıralama ve istatistik işlemleri."""

import csv
import math
import os

from .karadelik import Karadelik, TURLER


PROJE_DIZINI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARSAYILAN_CSV = os.path.join(PROJE_DIZINI, "data", "karadelikler.csv")
SIRALAMA_ALANLARI = (
    "isim", "kutle_gunes", "uzaklik_isik_yili", "olay_ufku_km", "galaksi",
    "tur",
)
CSV_BASLIKLARI = ["isim", "kutle_gunes", "uzaklik_isik_yili", "galaksi"]
TABLO_BASLIKLARI = (
    "No", "İsim", "Kütle (Güneş)", "Tür", "Uzaklık (ışık yılı)",
    "Olay ufku (km)", "Galaksi",
)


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
            ayirici = ";" if ";" in dosya.readline() else ","
            dosya.seek(0)
            okuyucu = csv.reader(dosya, delimiter=ayirici)
            basliklar = next(okuyucu, None)
            if basliklar is None:
                return [], ["CSV dosyası boş."]
            temiz_basliklar = []
            for baslik in basliklar:
                temiz_basliklar.append(baslik.strip())
            basliklar = temiz_basliklar
            if basliklar != CSV_BASLIKLARI:
                return [], [
                    "CSV sütunları şu sırada olmalı: "
                    + ", ".join(CSV_BASLIKLARI)
                ]

            for satir_no, satir in enumerate(okuyucu, start=2):
                if not "".join(satir).strip():
                    continue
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
    for item in veriler:
        if item.isim.casefold() == aranacak_isim:
            return True
    return False


def _alan_degeri(item, alan):
    """Sıralamada karşılaştırılacak değeri (ad, kütle, uzaklık...) verir."""
    if alan == "isim":
        return item.isim.casefold()
    if alan == "kutle_gunes":
        return item.kutle_gunes
    if alan == "uzaklik_isik_yili":
        return item.uzaklik_isik_yili
    if alan == "olay_ufku_km":
        return item.olay_ufku_km
    if alan == "galaksi":
        return item.galaksi.casefold()
    return item.tur_belirle()


def secim_sirala(veriler, alan="kutle_gunes", azalan=False):
    """Verileri istenen alana göre Selection Sort ile sıralar."""
    if alan not in SIRALAMA_ALANLARI:
        raise ValueError(f"Sıralama alanı desteklenmiyor: {alan}")

    sonuc = list(veriler)
    for baslangic in range(len(sonuc) - 1):
        secilen = baslangic
        for indeks in range(baslangic + 1, len(sonuc)):
            yeni = _alan_degeri(sonuc[indeks], alan)
            eski = _alan_degeri(sonuc[secilen], alan)
            if azalan:
                daha_uygun = yeni > eski
            else:
                daha_uygun = yeni < eski
            if daha_uygun:
                secilen = indeks
        sonuc[baslangic], sonuc[secilen] = sonuc[secilen], sonuc[baslangic]
    return sonuc


def ara(veriler, arama_metni):
    """Ad veya galaksi alanında büyük/küçük harften bağımsız arama yapar."""
    arama_metni = str(arama_metni).strip().casefold()
    if not arama_metni:
        return []
    sonuc = []
    for item in veriler:
        isimde_var = arama_metni in item.isim.casefold()
        galakside_var = arama_metni in item.galaksi.casefold()
        if isimde_var or galakside_var:
            sonuc.append(item)
    return sonuc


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
            raise ValueError(f"{ad} sayısal olmalıdır.")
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
    dagilim = {}
    for tur in TURLER:
        dagilim[tur] = 0
    toplam_kutle = 0.0
    for item in veriler:
        dagilim[item.tur_belirle()] += 1
        toplam_kutle += item.kutle_gunes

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
        "ortalama_kutle": toplam_kutle / sayi,
        "medyan_kutle": medyan,
        "en_kucuk_kutle": sirali_kutleler[0].kutle_gunes,
        "en_buyuk_kutle": sirali_kutleler[-1].kutle_gunes,
        "tur_dagilimi": dagilim,
    }


def sayi_yaz(deger, ondalik=2):
    """Sayıları Türkçe binlik ve ondalık ayıracıyla biçimlendirir."""
    metin = f"{deger:,.{ondalik}f}"
    return metin.replace(",", "_").replace(".", ",").replace("_", ".")


def _satiri_hizala(degerler, genislikler):
    """Her değeri sütun genişliğine göre doldurup " | " ile birleştirir."""
    parcalar = []
    for indeks, deger in enumerate(degerler):
        parcalar.append(deger.ljust(genislikler[indeks]))
    return " | ".join(parcalar)


def kayit_hucreleri(sira, item):
    """Bir kaydın tablo hücrelerini sıra numarasıyla birlikte metne çevirir."""
    return [
        str(sira),
        item.isim,
        sayi_yaz(item.kutle_gunes),
        item.tur_belirle(),
        sayi_yaz(item.uzaklik_isik_yili),
        sayi_yaz(item.olay_ufku_km, 6),
        item.galaksi,
    ]


def tablo_olustur(veriler):
    """Karadelikleri okunabilir, sabit genişlikli metin tablosuna çevirir."""
    satirlar = []
    for sira, item in enumerate(veriler, start=1):
        satirlar.append(kayit_hucreleri(sira, item))

    genislikler = []
    for indeks, baslik in enumerate(TABLO_BASLIKLARI):
        genislik = len(baslik)
        for satir in satirlar:
            genislik = max(genislik, len(satir[indeks]))
        genislikler.append(genislik)
    cizgiler = []
    for genislik in genislikler:
        cizgiler.append("-" * genislik)
    tablo_satirlari = [
        _satiri_hizala(TABLO_BASLIKLARI, genislikler),
        "-+-".join(cizgiler),
    ]
    for satir in satirlar:
        tablo_satirlari.append(_satiri_hizala(satir, genislikler))
    return "\n".join(tablo_satirlari)
