"""Temel modül testleri (standart kütüphane unittest)."""

import math
import os
import sys
import unittest

# Proje kökünü import yoluna ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.karadelik import (
    Karadelik,
    CEKIM_SABITI,
    ISIK_HIZI,
    GUNES_KUTLESI,
)
from src.veri_islemleri import (
    tekrar_var_mi,
    secim_sirala,
    filtrele,
    istatistik_hesapla,
)
from src.yapay_zeka import tahmin_et, dogruluk_testi


class TestKaradelik(unittest.TestCase):
    """Karadelik sınıfı testleri."""

    def setUp(self):
        self.cygnus = Karadelik("Cygnus X-1", 21.2, 7200, "Samanyolu")
        self.sagittarius = Karadelik("Sagittarius A*", 4154000, 26670, "Samanyolu")

    def test_olay_ufku_bir_gunes(self):
        """1 Güneş kütlesi için olay ufku yaklaşık 2,95 km olmalı."""
        kbh = Karadelik("Test", 1.0, 100, "Test")
        yaklasik = (
            2 * CEKIM_SABITI * GUNES_KUTLESI / ISIK_HIZI ** 2 / 1000
        )
        self.assertAlmostEqual(kbh.olay_ufku_km, yaklasik, places=2)

    def test_tur_sinirlari(self):
        """Kütle eşiklerine göre tür sınıflandırması doğru olmalı."""
        self.assertEqual(self.cygnus.tur_belirle(), "Yıldızsal")
        self.assertEqual(self.sagittarius.tur_belirle(), "Süper Kütleli")

    def test_gecersiz_kutle(self):
        """Negatif kütle ValueError vermeli."""
        with self.assertRaises(ValueError):
            Karadelik("Kotu", -5, 100, "Test")

    def test_gecersiz_uzaklik(self):
        """Sıfır uzaklık ValueError vermeli."""
        with self.assertRaises(ValueError):
            Karadelik("Kotu", 10, 0, "Test")


class TestVeriIslemleri(unittest.TestCase):
    """CSV ve veri işlemleri testleri."""

    def setUp(self):
        # A: Yıldızsal (<100), B: Orta Kütleli (100-100.000), C: Süper Kütleli (>=100.000)
        self.veriler = [
            Karadelik("A", 10, 100, "G1"),
            Karadelik("B", 50_000, 200, "G2"),
            Karadelik("C", 500_000, 300, "G3"),
        ]

    def test_tekrar_var_mi(self):
        """Aynı isim (büyük/küçük harf farkıyla) bulunmalı."""
        self.assertTrue(tekrar_var_mi(self.veriler, Karadelik("a", 1, 1, "x")))
        self.assertFalse(tekrar_var_mi(self.veriler, Karadelik("Z", 1, 1, "x")))

    def test_sirala_azalan(self):
        """Kütleye göre azalan sıralama en büyükten başlıyor olmalı."""
        sirali = secim_sirala(self.veriler, "kutle_gunes", azalan=True)
        self.assertEqual(sirali[0].isim, "C")
        self.assertEqual(sirali[-1].isim, "A")

    def test_filtre_tur(self):
        """Türe göre filtreleme sadece eşleşenleri döndürmeli."""
        sonuc = filtrele(self.veriler, tur="Süper Kütleli")
        self.assertEqual(len(sonuc), 1)
        self.assertEqual(sonuc[0].isim, "C")

    def test_istatistik(self):
        """İstatistik sözlüğü toplam ve tür dağılımını içermeli."""
        sonuc = istatistik_hesapla(self.veriler)
        self.assertEqual(sonuc["toplam"], 3)
        self.assertEqual(sonuc["tur_dagilimi"]["Yıldızsal"], 1)
        self.assertEqual(sonuc["tur_dagilimi"]["Orta Kütleli"], 1)
        self.assertEqual(sonuc["tur_dagilimi"]["Süper Kütleli"], 1)


class TestYapayZeka(unittest.TestCase):
    """k-NN ve doğruluk testi testleri."""

    def setUp(self):
        # Birden fazla Yıldızsal örneği, k=3'te çoğunluk doğru çıksın
        self.veriler = [
            Karadelik("A", 10, 100, "G1"),
            Karadelik("B", 12, 200, "G2"),
            Karadelik("C", 15, 300, "G3"),
            Karadelik("D", 500_000, 400, "G4"),
        ]

    def test_tahmin_yildizsal(self):
        """Küçük kütle Yıldızsal olarak tahmin edilmeli."""
        sonuc = tahmin_et(8, self.veriler, k=3)
        self.assertEqual(sonuc, "Yıldızsal")

    def test_dogruluk_testi(self):
        """Doğruluk testi yüzde 0-100 arasında olmalı."""
        sonuc = dogruluk_testi(self.veriler, k=3)
        self.assertGreaterEqual(sonuc["yuzde"], 0)
        self.assertLessEqual(sonuc["yuzde"], 100)


if __name__ == "__main__":
    unittest.main()
