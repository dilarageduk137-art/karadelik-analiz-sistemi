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
        self._memory_baglantisi = None
        self._memory_kapandi = False
        if self.db_yolu == ":memory:":
            self._memory_baglantisi = sqlite3.connect(":memory:")
        else:
            klasor = os.path.dirname(os.path.abspath(self.db_yolu))
            os.makedirs(klasor, exist_ok=True)
        self.tablo_olustur()

    def _baglanti_ac(self):
        """Bağlantı açar; bellek veritabanında tek bağlantıyı kullanır."""
        if self.db_yolu == ":memory:":
            if self._memory_kapandi:
                raise RuntimeError(
                    "Kapatılmış bellek veritabanı yeniden kullanılamaz."
                )
            return self._memory_baglantisi
        return sqlite3.connect(self.db_yolu)

    def _baglantiyi_kapat(self, baglanti):
        """Dosya bağlantısını kapatır; bellek bağlantısını açık bırakır."""
        if baglanti is not self._memory_baglantisi:
            baglanti.close()

    def kapat(self):
        """Bellek veritabanı kullanılıyorsa bağlantısını kapatır."""
        if self._memory_baglantisi is not None and not self._memory_kapandi:
            self._memory_baglantisi.close()
            self._memory_kapandi = True

    def tablo_olustur(self):
        """Veritabanı tablosu yoksa oluşturur."""
        baglanti = self._baglanti_ac()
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
            self._baglantiyi_kapat(baglanti)

    def kayit_ekle(self, karadelik):
        """Bir kaydı ekler; aynı ad varsa hiçbir şeyi değiştirmez."""
        if not isinstance(karadelik, Karadelik):
            raise TypeError("Veritabanına Karadelik nesnesi eklenmelidir.")
        baglanti = self._baglanti_ac()
        try:
            with baglanti:
                imlec = baglanti.execute(
                    EKLEME_SORGUSU, karadelik.kayit_degerleri()
                )
                return imlec.rowcount == 1
        finally:
            self._baglantiyi_kapat(baglanti)

    def toplu_kayit_ekle(self, karadelikler):
        """Kayıtları ekler ve gerçekten eklenen kayıt sayısını döndürür."""
        degerler = []
        for item in karadelikler:
            degerler.append(item.kayit_degerleri())
        if not degerler:
            return 0
        baglanti = self._baglanti_ac()
        eklenen = 0
        try:
            with baglanti:
                for kayit in degerler:
                    imlec = baglanti.execute(EKLEME_SORGUSU, kayit)
                    eklenen += imlec.rowcount
                return eklenen
        finally:
            self._baglantiyi_kapat(baglanti)

    def verileri_oku(self):
        """Tüm kayıtları Karadelik nesneleri olarak döndürür."""
        baglanti = self._baglanti_ac()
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
            self._baglantiyi_kapat(baglanti)
        karadelikler = []
        for isim, kutle, uzaklik, galaksi in satirlar:
            karadelikler.append(Karadelik(isim, kutle, uzaklik, galaksi))
        return karadelikler

    def kayit_sil(self, isim):
        """Verilen adlı kaydı siler; silindiyse True döndürür."""
        baglanti = self._baglanti_ac()
        try:
            with baglanti:
                imlec = baglanti.execute(
                    "DELETE FROM karadelikler WHERE isim = ?", (isim,)
                )
                return imlec.rowcount == 1
        finally:
            self._baglantiyi_kapat(baglanti)
