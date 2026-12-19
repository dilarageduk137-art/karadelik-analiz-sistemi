"""Karadelik Analiz Sistemi'nin tkinter penceresi."""

import os
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from .karadelik import Karadelik, TURLER
from .veri_islemleri import (
    TABLO_BASLIKLARI,
    VARSAYILAN_CSV,
    ara,
    csv_oku,
    filtrele,
    istatistik_hesapla,
    kayit_hucreleri,
    sayi_yaz,
    secim_sirala,
    tablo_olustur,
    tekrar_var_mi,
)
from .veritabani import Veritabani
from .yapay_zeka import dogruluk_testi, en_sik_tur_dogrulugu, tahmin_et

SIRALAMA_SECENEKLERI = {
    "Ad": "isim",
    "Kütle": "kutle_gunes",
    "Uzaklık": "uzaklik_isik_yili",
    "Olay ufku": "olay_ufku_km",
}
YAKLASMA_KATSAYILARI = (3.0, 2.0, 1.5, 1.0, 0.5)
# Tanıdık uzunluklar (km), küçükten büyüğe sıralı.
OLCEKLER = (
    ("Everest Dağı'nın yüksekliğinin", 8.849),
    ("Dünya'nın yarıçapının", 6_371.0),
    ("Güneş'in yarıçapının", 695_700.0),
    ("Dünya ile Güneş arasındaki uzaklığın", 149_597_870.7),
)
FORM_ALANLARI = ("Ad", "Kütle (Güneş)", "Uzaklık (ışık yılı)", "Galaksi")
SUTUN_GENISLIKLERI = {"No": 45, "Tür": 110, "Olay ufku (km)": 210}


def _verileri_birlestir(csv_verileri, db_verileri):
    """CSV ve veritabanını ada göre birleştirip tekrarı önler."""
    birlesik = list(csv_verileri)
    isimler = set()
    for kayit in birlesik:
        isimler.add(kayit.isim.casefold())
    for kayit in db_verileri:
        if kayit.isim.casefold() not in isimler:
            birlesik.append(kayit)
            isimler.add(kayit.isim.casefold())
    return birlesik


def _verileri_yukle():
    """CSV'yi okur, SQLite'taki form kayıtlarıyla birleştirir."""
    csv_verileri, hatalar = csv_oku()
    uyari = ""
    try:
        veritabani = Veritabani()
        # CSV veritabanına kopyalanmaz: silinen satır geri gelmesin.
        db_verileri = veritabani.verileri_oku()
    except (OSError, sqlite3.Error, ValueError) as hata:
        veritabani, db_verileri = None, []
        uyari = f"Veritabanı açılamadı, yalnızca CSV kullanılıyor: {hata}"
    veriler = _verileri_birlestir(csv_verileri, db_verileri)
    return veriler, hatalar, veritabani, uyari


def _istatistik_metni(veriler):
    """Kayıt sayısını, kütle istatistiklerini ve tür dağılımını yazar."""
    sonuc = istatistik_hesapla(veriler)
    satirlar = [
        f"Toplam kayıt: {sonuc['toplam']}",
        f"Ortalama kütle: {sayi_yaz(sonuc['ortalama_kutle'])} Güneş kütlesi",
        f"Medyan kütle: {sayi_yaz(sonuc['medyan_kutle'])} Güneş kütlesi",
    ]
    if sonuc["en_kucuk_kutle"] is not None:
        satirlar.append(f"En küçük kütle: {sayi_yaz(sonuc['en_kucuk_kutle'])}")
        satirlar.append(f"En büyük kütle: {sayi_yaz(sonuc['en_buyuk_kutle'])}")
    satirlar.append("Tür dağılımı:")
    for tur, sayi in sonuc["tur_dagilimi"].items():
        satirlar.append(f"  {tur}: {sayi}")
    return satirlar


def _knn_metni(veriler):
    """k-NN doğruluk testini çalıştırır, sonucu satır satır döndürür."""
    if len(veriler) < 2:
        return ["Doğruluk testi için en az iki geçerli kayıt gerekir."]
    sonuc = dogruluk_testi(veriler, k=3)
    toplam = sonuc["toplam"]
    satirlar = [
        f"k-NN doğruluğu: {sonuc['dogru']}/{toplam} "
        f"(%{sayi_yaz(sonuc['yuzde'], 1)})"
    ]
    for tahmin in sonuc["tahminler"]:
        if not tahmin["dogru"]:
            satirlar.append(
                f"  Yanlış tahmin: {tahmin['isim']} (gerçek: "
                f"{tahmin['gercek_tur']}, model: {tahmin['tahmin']})"
            )
    basit = en_sik_tur_dogrulugu(veriler)
    satirlar.append(
        f"Karşılaştırma: hep en sık türü söyleyen basit tahmin {basit}/"
        f"{toplam} (%{sayi_yaz(basit * 100 / toplam, 1)}) doğru."
    )
    satirlar.append("Test, her kaydı sırayla eğitimden çıkararak yapılır.")
    return satirlar


def _simulasyon_metni(karadelik):
    """Bir cismin olay ufkuna adım adım yaklaşmasını anlatır."""
    olay_ufku = karadelik.olay_ufku_km
    satirlar = [
        f"{karadelik.isim} için olay ufku: {sayi_yaz(olay_ufku)} km",
        _olcek_metni(olay_ufku),
        "Cisim olay ufkuna doğru yaklaşıyor:",
    ]
    for katsayi in YAKLASMA_KATSAYILARI:
        if katsayi > 1:
            durum = "olay ufkunun dışında"
        elif katsayi == 1:
            durum = "olay ufkuna ulaştı"
        else:
            durum = "olay ufkunun içinde"
        satirlar.append(f"  {sayi_yaz(katsayi * olay_ufku)} km: {durum}")
    return satirlar


def _olcek_metni(olay_ufku_km):
    """Olay ufkunu, kendinden küçük en büyük tanıdık uzunlukla kıyaslar."""
    ad, uzunluk = OLCEKLER[0]
    for aday_ad, aday_uzunluk in OLCEKLER:
        if olay_ufku_km >= aday_uzunluk:
            ad, uzunluk = aday_ad, aday_uzunluk
    return f"Ölçek: {ad} {sayi_yaz(olay_ufku_km / uzunluk)} katı."


def _raporu_yaz(veriler, hatalar):
    """İstatistikleri, tabloyu ve CSV hatalarını metin dosyasına yazar."""
    rapor_yolu = os.path.join(
        os.path.dirname(VARSAYILAN_CSV), "analiz_raporu.txt"
    )
    satirlar = ["KARADELİK ANALİZ RAPORU", "=" * 24]
    satirlar.append(f"Hatalı CSV satırı: {len(hatalar)}")
    satirlar.extend(_istatistik_metni(veriler))
    satirlar.extend(["", "Kayıt tablosu:", tablo_olustur(veriler), ""])
    satirlar.append("CSV hataları:")
    for hata in hatalar:
        satirlar.append(f"  {hata}")
    with open(rapor_yolu, "w", encoding="utf-8") as dosya:
        dosya.write("\n".join(satirlar) + "\n")
    return rapor_yolu


def _dugme(ust, metin, komut):
    """Bir düğmeyi soldan sağa dizilecek biçimde ekler."""
    ttk.Button(ust, text=metin, command=komut).pack(side="left", padx=4)


class KaradelikPenceresi:
    """Tabloyu, düğmeleri ve sonuç alanını yöneten ana pencere."""

    def __init__(self, pencere):
        """Verileri yükler, pencereyi kurar ve tabloyu doldurur."""
        self.pencere = pencere
        sonuc = _verileri_yukle()
        self.veriler, self.hatalar, self.veritabani, uyari = sonuc
        self.gosterilen = list(self.veriler)
        pencere.title("Karadelik Analiz Sistemi")
        pencere.geometry("1150x720")
        pencere.report_callback_exception = self._hata_goster
        self._ust_cubugu_kur()
        self._tabloyu_kur()
        self._alt_bolumu_kur()
        self._tabloyu_doldur(self.veriler)
        satirlar = [f"{len(self.hatalar)} hatalı CSV satırı atlandı:"]
        for hata in self.hatalar:
            satirlar.append(f"  - {hata}")
        if uyari:
            satirlar.append(uyari)
        self._yaz(satirlar)

    def _ust_cubugu_kur(self):
        """Arama, tür filtresi ve sıralama denetimlerini yerleştirir."""
        cubuk = ttk.Frame(self.pencere, padding=8)
        cubuk.pack(fill="x")
        ttk.Label(cubuk, text="Ad veya galaksi:").pack(side="left")
        self.arama = ttk.Entry(cubuk, width=20)
        self.arama.pack(side="left", padx=4)
        ttk.Label(cubuk, text="Tür:").pack(side="left", padx=(8, 0))
        self.tur = ttk.Combobox(
            cubuk, values=("Tümü",) + TURLER, width=14, state="readonly"
        )
        self.tur.set("Tümü")
        self.tur.pack(side="left", padx=4)
        _dugme(cubuk, "Ara / filtrele", self.ara_ve_filtrele)
        ttk.Label(cubuk, text="Sırala:").pack(side="left", padx=(24, 0))
        self.siralama = ttk.Combobox(
            cubuk, values=tuple(SIRALAMA_SECENEKLERI), width=10,
            state="readonly",
        )
        self.siralama.set("Kütle")
        self.siralama.pack(side="left", padx=4)
        self.azalan = tk.BooleanVar(value=True)
        ttk.Checkbutton(cubuk, text="Azalan", variable=self.azalan).pack(
            side="left"
        )
        _dugme(cubuk, "Sırala", self.sirala)

    def _tabloyu_kur(self):
        """Kayıt tablosunu ve dikey kaydırma çubuğunu yerleştirir."""
        cerceve = ttk.Frame(self.pencere, padding=(8, 0))
        cerceve.pack(fill="both", expand=True)
        self.tablo = ttk.Treeview(
            cerceve, columns=TABLO_BASLIKLARI, show="headings", height=10
        )
        for baslik in TABLO_BASLIKLARI:
            self.tablo.heading(baslik, text=baslik, anchor="w")
            genislik = SUTUN_GENISLIKLERI.get(baslik, 160)
            self.tablo.column(baslik, width=genislik)
        kaydirma = ttk.Scrollbar(
            cerceve, orient="vertical", command=self.tablo.yview
        )
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

    def _alt_bolumu_kur(self):
        """İşlem düğmelerini, yeni kayıt formunu ve sonuç alanını kurar."""
        dugmeler = ttk.Frame(self.pencere, padding=8)
        dugmeler.pack(fill="x")
        _dugme(dugmeler, "İstatistik", self.istatistik_goster)
        _dugme(dugmeler, "k-NN testi", self.knn_testi)
        _dugme(dugmeler, "Yaklaşma simülasyonu", self.simulasyon)
        _dugme(dugmeler, "Seçili kaydı sil", self.secili_kaydi_sil)
        _dugme(dugmeler, "Raporu kaydet", self.rapor_kaydet)
        form = ttk.LabelFrame(self.pencere, text="Yeni karadelik", padding=8)
        form.pack(fill="x", padx=8)
        self.form_girdileri = []
        for alan in FORM_ALANLARI:
            ttk.Label(form, text=alan).pack(side="left")
            girdi = ttk.Entry(form, width=16)
            girdi.pack(side="left", padx=(4, 12))
            self.form_girdileri.append(girdi)
        _dugme(form, "Kaydet", self.yeni_kayit_ekle)
        self.sonuc = tk.Text(self.pencere, height=9, wrap="word")
        self.sonuc.pack(fill="both", padx=8, pady=8)
        self.durum = ttk.Label(self.pencere, padding=(8, 0, 8, 8))
        self.durum.pack(fill="x")

    def _hata_goster(self, _tur, hata, _iz):
        """Beklenmeyen bir hatada pencereyi kapatmadan mesaj gösterir."""
        messagebox.showerror("İşlem tamamlanamadı", str(hata))

    def _yaz(self, satirlar):
        """Sonuç alanını temizleyip verilen satırları yazar."""
        self.sonuc.delete("1.0", "end")
        self.sonuc.insert("end", "\n".join(satirlar))

    def _tabloyu_doldur(self, kayitlar):
        """Tabloyu verilen kayıtlarla yeniler, durum satırını günceller."""
        self.gosterilen = list(kayitlar)
        self.tablo.delete(*self.tablo.get_children())
        for sira, kayit in enumerate(self.gosterilen, start=1):
            self.tablo.insert(
                "", "end", iid=str(sira), values=kayit_hucreleri(sira, kayit)
            )
        self.durum.config(
            text=f"Gösterilen: {len(self.gosterilen)}  |  Geçerli kayıt: "
            f"{len(self.veriler)}  |  Atlanan CSV satırı: {len(self.hatalar)}"
        )

    def _secili_kayit(self):
        """Tabloda seçili kaydı döndürür; seçim yoksa uyarır."""
        secim = self.tablo.selection()
        if not secim:
            messagebox.showinfo("Seçim yok", "Önce tablodan bir kayıt seç.")
            return None
        return self.gosterilen[int(secim[0]) - 1]

    def ara_ve_filtrele(self):
        """Ad veya galaksi metnine ve seçilen türe göre tabloyu süzer."""
        sonuc = self.veriler
        if self.arama.get().strip():
            sonuc = ara(sonuc, self.arama.get())
        if self.tur.get() in TURLER:
            sonuc = filtrele(sonuc, tur=self.tur.get())
        self._tabloyu_doldur(sonuc)
        if not sonuc:
            self._yaz(["Gösterilecek geçerli kayıt yok."])

    def sirala(self):
        """Tablodaki kayıtları seçilen alana göre Selection Sort ile dizer."""
        alan = SIRALAMA_SECENEKLERI[self.siralama.get()]
        sirali = secim_sirala(self.gosterilen, alan, self.azalan.get())
        self._tabloyu_doldur(sirali)

    def istatistik_goster(self):
        """Bütün kayıtların istatistiklerini sonuç alanına yazar."""
        self._yaz(_istatistik_metni(self.veriler))

    def knn_testi(self):
        """k-NN doğruluk testinin sonucunu yazar."""
        self._yaz(_knn_metni(self.veriler))

    def simulasyon(self):
        """Seçili karadelik için yaklaşma simülasyonunu yazar."""
        karadelik = self._secili_kayit()
        if karadelik is not None:
            self._yaz(_simulasyon_metni(karadelik))

    def yeni_kayit_ekle(self):
        """Formdaki bilgileri doğrular, veritabanına ve listeye ekler."""
        if self.veritabani is None:
            messagebox.showwarning("Kayıt eklenmedi", "Veritabanı açılamadı.")
            return
        degerler = []
        for girdi in self.form_girdileri:
            degerler.append(girdi.get())
        if "." in degerler[1] + degerler[2]:
            messagebox.showerror(
                "Kayıt eklenmedi",
                "Nokta kullanma: 50.000 yerine 50000, 12.5 yerine 12,5 yaz.",
            )
            return
        try:
            karadelik = Karadelik(*degerler)
        except ValueError as hata:
            messagebox.showerror("Kayıt eklenmedi", str(hata))
            return
        tekrar = tekrar_var_mi(self.veriler, karadelik)
        if tekrar or not self.veritabani.kayit_ekle(karadelik):
            messagebox.showerror("Kayıt eklenmedi", "Bu ad zaten kayıtlı.")
            return
        tahmin = tahmin_et(karadelik, self.veriler) if self.veriler else "yok"
        self.veriler.append(karadelik)
        self._tabloyu_doldur(self.veriler)
        for girdi in self.form_girdileri:
            girdi.delete(0, "end")
        self._yaz([
            f"'{karadelik.isim}' kaydedildi. Türü: {karadelik.tur_belirle()}"
            f", k-NN tahmini: {tahmin}."
        ])

    def secili_kaydi_sil(self):
        """Seçili kayıt sonradan eklendiyse onay alıp siler."""
        karadelik = self._secili_kayit()
        if karadelik is None:
            return
        csv_isimleri = {kayit.isim.casefold() for kayit in csv_oku()[0]}
        csvde_var = karadelik.isim.casefold() in csv_isimleri
        if self.veritabani is None or csvde_var:
            messagebox.showinfo(
                "Silinmedi", "Yalnızca sonradan eklenen kayıtlar silinir."
            )
            return
        if not messagebox.askyesno("Kaydı sil", f"{karadelik.isim} silinsin?"):
            return
        if self.veritabani.kayit_sil(karadelik.isim):
            self.veriler.remove(karadelik)
            self._tabloyu_doldur(self.veriler)
            self._yaz([f"'{karadelik.isim}' silindi."])

    def rapor_kaydet(self):
        """Raporu data/analiz_raporu.txt dosyasına yazar."""
        try:
            rapor_yolu = _raporu_yaz(self.veriler, self.hatalar)
        except OSError as hata:
            messagebox.showerror("Rapor yazılamadı", str(hata))
            return
        self._yaz([f"Rapor kaydedildi: {rapor_yolu}"])


def arayuzu_baslat():
    """Ana pencereyi açar; pencere kapanınca program biter."""
    pencere = tk.Tk()
    KaradelikPenceresi(pencere)
    pencere.mainloop()
