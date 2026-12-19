"""Karadelik kayıtlarını SQLite veritabanında saklar."""

import os
import sqlite3

from .karadelik import Karadelik
from .veri_islemleri import PROJE_DIZINI


VARSAYILAN_DB = os.path.join(PROJE_DIZINI, "karadelikler.db")
EKLEME_SORGUSU = """
    INSERT OR IGNORE INTO karadelikler
        (isim, kutle_gunes, uzaklik_isik_yili, galaksi)
    VALUES (?, ?, ?, ?)
"""


class Veritabani:
    """SQLite bağlantılarını kısa işlemler halinde açıp kapatır."""

    def __init__(self, db_yolu=VARSAYILAN_DB):
        """Veritabanı yolunu saklar, klasörü hazırlar, tabloyu kurar."""
        self.db_yolu = db_yolu
        klasor = os.path.dirname(os.path.abspath(self.db_yolu))
        os.makedirs(klasor, exist_ok=True)
        self.tablo_olustur()

    def tablo_olustur(self):
        """Veritabanı tablosu yoksa oluşturur."""
        baglanti = sqlite3.connect(self.db_yolu)
        try:
            with baglanti:
                baglanti.execute(
                    """
                    CREATE TABLE IF NOT EXISTS karadelikler (
                        isim TEXT PRIMARY KEY COLLATE NOCASE,
                        kutle_gunes REAL NOT NULL CHECK (kutle_gunes > 0),
                        uzaklik_isik_yili REAL NOT NULL
                            CHECK (uzaklik_isik_yili > 0),
                        galaksi TEXT NOT NULL
                    )
                    """
                )
        finally:
            baglanti.close()

    def kayit_ekle(self, karadelik):
        """Bir kaydı ekler; aynı ad varsa hiçbir şeyi değiştirmez."""
        if not isinstance(karadelik, Karadelik):
            raise TypeError("Veritabanına Karadelik nesnesi eklenmelidir.")
        baglanti = sqlite3.connect(self.db_yolu)
        try:
            with baglanti:
                imlec = baglanti.execute(
                    EKLEME_SORGUSU, karadelik.kayit_degerleri()
                )
                return imlec.rowcount == 1
        finally:
            baglanti.close()

    def verileri_oku(self):
        """Geçerli kayıtları Karadelik nesneleri olarak döndürür."""
        baglanti = sqlite3.connect(self.db_yolu)
        try:
            with baglanti:
                satirlar = baglanti.execute(
                    """
                    SELECT isim, kutle_gunes, uzaklik_isik_yili, galaksi
                    FROM karadelikler
                    ORDER BY isim COLLATE NOCASE
                    """
                ).fetchall()
        finally:
            baglanti.close()
        karadelikler = []
        for isim, kutle, uzaklik, galaksi in satirlar:
            try:
                karadelikler.append(Karadelik(isim, kutle, uzaklik, galaksi))
            except ValueError:
                continue  # Kurallar sonradan değiştiyse eski kayıt atlanır
        return karadelikler

    def kayit_sil(self, isim):
        """Verilen adlı kaydı siler; silindiyse True döndürür."""
        baglanti = sqlite3.connect(self.db_yolu)
        try:
            with baglanti:
                imlec = baglanti.execute(
                    "DELETE FROM karadelikler WHERE isim = ?", (isim,)
                )
                return imlec.rowcount == 1
        finally:
            baglanti.close()
