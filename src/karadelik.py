"""Karadelik sınıfı ve Schwarzschild olay ufku (Rs = 2GM / c²) hesaplamaları."""

CEKIM_SABITI = 6.674e-11       # Evrensel çekim sabiti G (m³ / kg·s²)
ISIK_HIZI = 299_792_458        # Işık hızı c (m/s)
GUNES_KUTLESI = 1.989e30       # Bir Güneş kütlesi (kg)
YILDIZSAL_UST_SINIR = 100.0
ORTA_KUTLELI_UST_SINIR = 100_000.0
TURLER = ("Yıldızsal", "Orta Kütleli", "Süper Kütleli")


class Karadelik:
    """Bir karadeliğin temel fiziksel özelliklerini tutan sınıf."""

    def __init__(self, isim, kutle_gunes, uzaklik_isik_yili, galaksi):
        self.isim = isim
        self.kutle_gunes = kutle_gunes
        self.uzaklik_isik_yili = uzaklik_isik_yili
        self.galaksi = galaksi
        self.kutle_kg = kutle_gunes * GUNES_KUTLESI
        # Olay ufku sıralama ve filtrelemede tekrar hesaplanmasın diye bir kez saklanır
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
