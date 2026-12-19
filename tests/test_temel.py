"""Temel otomatik testler; proje klasöründe python -m unittest ile çalışır."""

import os
import sqlite3
import tempfile
import unittest

from src.karadelik import Karadelik
from src.veri_islemleri import csv_oku
from src.veritabani import Veritabani
from src.yapay_zeka import dogruluk_testi


class TemelTestler(unittest.TestCase):
    """Örnek veriyi, tür sınırını, Excel CSV'sini ve veritabanını dener."""

    def test_ornek_veri(self):
        """Örnek CSV: 40 geçerli kayıt, 7 hatalı satır ve k-NN 38/40."""
        veriler, hatalar = csv_oku()
        self.assertEqual((len(veriler), len(hatalar)), (40, 7))
        self.assertEqual(dogruluk_testi(veriler)["dogru"], 38)

    def test_tur_siniri(self):
        """100 Güneş kütlesi Orta Kütleli, 99,9 Yıldızsal sayılır."""
        orta = Karadelik("A", "100", 1, "B")
        yildizsal = Karadelik("A", "99,9", 1, "B")
        self.assertEqual(orta.tur_belirle(), "Orta Kütleli")
        self.assertEqual(yildizsal.tur_belirle(), "Yıldızsal")

    def test_excel_csv(self):
        """Türkçe Excel'in cp1254 ve noktalı virgülle kaydettiği CSV okunur."""
        with tempfile.TemporaryDirectory() as klasor:
            yol = os.path.join(klasor, "excel.csv")
            with open(yol, "w", encoding="cp1254") as dosya:
                dosya.write("isim;kutle_gunes;uzaklik_isik_yili;galaksi\n")
                dosya.write("M33 X-7;15,65;3000000;Üçgen Galaksisi\n")
            veriler, hatalar = csv_oku(yol)
        self.assertEqual((len(veriler), hatalar), (1, []))

    def test_veritabani(self):
        """Aynı ad ikinci kez eklenmez; kurala uymayan eski satır atlanır."""
        with tempfile.TemporaryDirectory() as klasor:
            db = Veritabani(os.path.join(klasor, "deneme.db"))
            self.assertTrue(db.kayit_ekle(Karadelik("A", 5, 1, "B")))
            self.assertFalse(db.kayit_ekle(Karadelik("a", 5, 1, "B")))
            baglanti = sqlite3.connect(db.db_yolu)
            with baglanti:
                baglanti.execute(
                    "INSERT INTO karadelikler VALUES ('Dev', 1e15, 1, 'B')"
                )
            baglanti.close()
            self.assertEqual(len(db.verileri_oku()), 1)
