"""Standart kütüphaneyle k-en yakın komşu tür tahmini."""

import math

from .karadelik import Karadelik


def _kutle_al(ornek):
    """Karadelik nesnesinden veya sayısal girdiden pozitif kütle alır."""
    if isinstance(ornek, Karadelik):
        deger = ornek.kutle_gunes
    else:
        deger = ornek
    try:
        kutle = float(deger)
    except (TypeError, ValueError):
        raise ValueError(
            "Tahmin için pozitif bir kütle girilmelidir."
        )
    if not math.isfinite(kutle) or kutle <= 0:
        raise ValueError(
            "Tahmin için pozitif ve sonlu bir kütle girilmelidir."
        )
    return kutle


def _uzakligi_al(komsu):
    """Komşu demetinden uzaklığı döndürür; sıralama buna göre yapılır."""
    return komsu[0]


def tahmin_et(ornek, egitim_verileri, k=3):
    """Log kütle farkına göre en yakın k komşunun çoğunluk türünü seçer."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k pozitif bir tam sayı olmalıdır.")
    if not egitim_verileri:
        raise ValueError("Tahmin için eğitim verisi bulunamadı.")

    ornek_kutlesi = _kutle_al(ornek)
    komsular = []
    for karadelik in egitim_verileri:
        uzaklik = abs(
            math.log10(ornek_kutlesi) - math.log10(karadelik.kutle_gunes)
        )
        komsular.append((uzaklik, karadelik.tur_belirle()))
    komsular.sort(key=_uzakligi_al)
    secilenler = komsular[:k]

    oylar = {}
    for _, tur in secilenler:
        oylar[tur] = oylar.get(tur, 0) + 1
    en_yuksek_oy = max(oylar.values())
    esit_turlar = []
    for tur, oy in oylar.items():
        if oy == en_yuksek_oy:
            esit_turlar.append(tur)

    # Eşitlikte en yakın komşunun türü sonucu belirler.
    for _, tur in secilenler:
        if tur in esit_turlar:
            return tur
    return secilenler[0][1]


def dogruluk_testi(veriler, k=3):
    """Her kaydı sırayla dışarıda bırakarak leave-one-out doğruluğu ölçer."""
    if len(veriler) < 2:
        return {
            "dogru": 0,
            "toplam": len(veriler),
            "yuzde": 0.0,
            "tahminler": [],
        }

    tahminler = []
    dogru_sayisi = 0
    for indeks, gercek_ornek in enumerate(veriler):
        egitim = veriler[:indeks] + veriler[indeks + 1:]
        gercek_tur = gercek_ornek.tur_belirle()
        tahmin = tahmin_et(gercek_ornek, egitim, k)
        dogru = tahmin == gercek_tur
        if dogru:
            dogru_sayisi += 1
        tahminler.append({
            "isim": gercek_ornek.isim,
            "gercek_tur": gercek_tur,
            "tahmin": tahmin,
            "dogru": dogru,
        })

    return {
        "dogru": dogru_sayisi,
        "toplam": len(veriler),
        "yuzde": dogru_sayisi * 100 / len(veriler),
        "tahminler": tahminler,
    }


def en_sik_tur_dogrulugu(veriler):
    """Hep en sık görülen türü söyleyen basit tahminin doğru sayısını verir."""
    sayilar = {}
    for karadelik in veriler:
        tur = karadelik.tur_belirle()
        sayilar[tur] = sayilar.get(tur, 0) + 1
    en_cok = 0
    for sayi in sayilar.values():
        if sayi > en_cok:
            en_cok = sayi
    return en_cok
