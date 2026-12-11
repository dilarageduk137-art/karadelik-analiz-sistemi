"""Karadelik kayıtlarını SQLite veritabanında saklar."""

import os
import sqlite3

from .karadelik import Karadelik


PROJE_DIZINI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARSAYILAN_DB = os.path.join(PROJE_DIZINI, "karadelikler.db")


class Veritabani:
    """SQLite bağlantılarını kısa işlemler halinde açıp kapatır."""

    def __init__(self, db_yolu=VARSAYILAN_DB):
        """Veritabanı yolunu saklar, klasörü hazırlar, tabloyu kurar."""
        self.db_yolu = db_yolu
        self._memory_baglantisi = None
        self._memory_kapandi = False
        if self.db_yolu == ":memory:":
            self._memory_baglantisi = sqlite3.connect(":memory:")
            self._memory_baglantisi.row_factory = sqlite3.Row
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
        baglanti = sqlite3.connect(self.db_yolu)
        baglanti.row_factory = sqlite3.Row
        return baglanti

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
                    """
                    INSERT OR IGNORE INTO karadelikler
                        (isim, kutle_gunes, uzaklik_isik_yili, galaksi)
                    VALUES (?, ?, ?, ?)
                    """,
                    karadelik.kayit_degerleri(),
                )
                return imlec.rowcount == 1
        finally:
            self._baglantiyi_kapat(baglanti)

    def toplu_kayit_ekle(self, karadelikler):
        """Kayıtları ekler ve gerçekten eklenen kayıt sayısını döndürür."""
        degerler = [item.kayit_degerleri() for item in karadelikler]
        if not degerler:
            return 0
        baglanti = self._baglanti_ac()
        try:
            with baglanti:
                imlec = baglanti.executemany(
                    """
                    INSERT OR IGNORE INTO karadelikler
                        (isim, kutle_gunes, uzaklik_isik_yili, galaksi)
                    VALUES (?, ?, ?, ?)
                    """,
                    degerler,
                )
                return imlec.rowcount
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
        return [
            Karadelik(
                satir["isim"], satir["kutle_gunes"],
                satir["uzaklik_isik_yili"], satir["galaksi"],
            )
            for satir in satirlar
        ]
