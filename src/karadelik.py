"""Karadelik sınıfı, kütle türü ve Schwarzschild olay ufku hesaplamaları."""

import math

CEKIM_SABITI = 6.674e-11       # Evrensel çekim sabiti G (m³ / kg·s²)
ISIK_HIZI = 299_792_458        # Işık hızı c (m/s)
GUNES_KUTLESI = 1.989e30       # Bir Güneş kütlesi (kg)
YILDIZSAL_UST_SINIR = 100.0
ORTA_KUTLELI_UST_SINIR = 100_000.0
TURLER = ("Yıldızsal", "Orta Kütleli", "Süper Kütleli")
MAKSIMUM_KUTLE_GUNES = 1_000_000_000_000.0


def _pozitif_sayi(deger, alan_adi):
    """Sonlu ve pozitif bir sayıya çevirir; değilse açıklayıcı hata verir."""
    if isinstance(deger, bool):
        raise ValueError(f"{alan_adi} sayısal olmalıdır.")
    try:
        sayi = float(deger)
    except (TypeError, ValueError):
        raise ValueError(f"{alan_adi} sayısal olmalıdır.") from None
    if not math.isfinite(sayi) or sayi <= 0:
        raise ValueError(f"{alan_adi} sıfırdan büyük ve sonlu olmalıdır.")
    return sayi


class Karadelik:
    """Bir karadeliğin temel fiziksel özelliklerini tutan sınıf."""

    def __init__(self, isim, kutle_gunes, uzaklik_isik_yili, galaksi):
        """Alanları doğrular, kütleyi kg'a çevirir, olay ufkunu hesaplar."""
        if not isinstance(isim, str) or not isim.strip():
            raise ValueError("Karadeliğin adı boş olamaz.")
        if not isinstance(galaksi, str) or not galaksi.strip():
            raise ValueError("Galaksi adı boş olamaz.")

        self.isim = isim.strip()
        self.kutle_gunes = _pozitif_sayi(kutle_gunes, "Kütle")
        if self.kutle_gunes > MAKSIMUM_KUTLE_GUNES:
            ust_sinir = f"{MAKSIMUM_KUTLE_GUNES:,.0f}".replace(",", ".")
            raise ValueError(
                f"Kütle {ust_sinir} Güneş kütlesini aşamaz."
            )
        self.uzaklik_isik_yili = _pozitif_sayi(
            uzaklik_isik_yili, "Uzaklık"
        )
        self.galaksi = galaksi.strip()
        self.kutle_kg = self.kutle_gunes * GUNES_KUTLESI
        # Olay ufku, sıralama ve filtrelemede tekrar tekrar hesaplanmasın
        # diye nesne oluşurken bir kez hesaplanıp saklanır.
        self.olay_ufku_km = self.olay_ufku_hesapla()

    def tur_belirle(self):
        """Güneş kütlesine göre karadeliğin türünü belirler."""
        if self.kutle_gunes < YILDIZSAL_UST_SINIR:
            return TURLER[0]
        if self.kutle_gunes < ORTA_KUTLELI_UST_SINIR:
            return TURLER[1]
        return TURLER[2]

    def olay_ufku_hesapla(self):
        """Schwarzschild olay ufku yarıçapını kilometre cinsinden hesaplar."""
        yaricap_metre = 2 * CEKIM_SABITI * self.kutle_kg / ISIK_HIZI ** 2
        return yaricap_metre / 1000

    def kayit_degerleri(self):
        """Veritabanı ekleme sorgusu için nitelikleri liste olarak döndürür."""
        return [
            self.isim,
            self.kutle_gunes,
            self.uzaklik_isik_yili,
            self.galaksi,
        ]
