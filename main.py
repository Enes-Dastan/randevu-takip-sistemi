"""
Sağlıklı Yaşam Kompleksi - Terminal Randevu ve Gelir Takip Sistemi
"""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

DOSYA_YOLU = Path(__file__).resolve().parent / "randevular.json"

DURUM_AKTIF = "Aktif"
DURUM_TAMAMLANDI = "Tamamlandı"
DURUM_IPTAL = "İptal Edildi"
GECERLI_DURUMLAR = {DURUM_AKTIF, DURUM_TAMAMLANDI, DURUM_IPTAL}

HIZMETLER = {
    "Klasik Masaj": {"ucret": 1200.0, "maliyet": 450.0},
    "Aromaterapi Masajı": {"ucret": 1500.0, "maliyet": 600.0},
    "Hamam & Kese Köpük": {"ucret": 1100.0, "maliyet": 400.0},
    "Sauna & Buhar Terapisi": {"ucret": 800.0, "maliyet": 250.0},
    "Cilt Bakımı": {"ucret": 1800.0, "maliyet": 750.0},
    "Fizyoterapi Seansı": {"ucret": 2000.0, "maliyet": 850.0},
    "Reformer Pilates (Bireysel)": {"ucret": 1400.0, "maliyet": 500.0},
    "Diyetisyen Danışmanlığı": {"ucret": 1300.0, "maliyet": 400.0},
}


class TemelRandevu:
    """Temel randevu bilgilerini ve durum işlemlerini tutan üst sınıf."""

    def __init__(self, randevu_id, musteri_adi, tarih, saat, durum=DURUM_AKTIF):
        self.randevu_id = int(randevu_id)
        self.musteri_adi = musteri_adi.strip()
        self.tarih = tarih.strip()
        self.saat = saat.strip()
        self.durum = durum if durum in GECERLI_DURUMLAR else DURUM_AKTIF

    def iptal_et(self):
        if self.durum != DURUM_AKTIF:
            return False
        self.durum = DURUM_IPTAL
        return True

    def tamamla(self):
        if self.durum != DURUM_AKTIF:
            return False
        self.durum = DURUM_TAMAMLANDI
        return True

    def to_dict(self):
        return {
            "randevu_id": self.randevu_id,
            "musteri_adi": self.musteri_adi,
            "tarih": self.tarih,
            "saat": self.saat,
            "durum": self.durum,
        }


class SaglikRandevusu(TemelRandevu):
    """TemelRandevu sınıfından kalıtım alan sağlıklı yaşam hizmeti randevusu."""

    def __init__(
        self,
        randevu_id,
        musteri_adi,
        tarih,
        saat,
        hizmet_turu,
        ucret,
        maliyet,
        durum=DURUM_AKTIF,
        sure_saat=1,
    ):
        super().__init__(randevu_id, musteri_adi, tarih, saat, durum)
        self.hizmet_turu = hizmet_turu.strip()
        self.ucret = float(ucret)
        self.maliyet = float(maliyet)
        self.sure_saat = int(sure_saat)

    def kar_hesapla(self):
        return self.ucret - self.maliyet

    def to_dict(self):
        veri = super().to_dict()
        veri.update(
            {
                "hizmet_turu": self.hizmet_turu,
                "ucret": self.ucret,
                "maliyet": self.maliyet,
                "sure_saat": self.sure_saat,
            }
        )
        return veri

    @classmethod
    def from_dict(cls, veri):
        varsayilan = HIZMETLER.get(veri["hizmet_turu"], {"ucret": 0.0, "maliyet": 0.0})
        return cls(
            randevu_id=veri["randevu_id"],
            musteri_adi=veri["musteri_adi"],
            tarih=veri["tarih"],
            saat=veri["saat"],
            hizmet_turu=veri["hizmet_turu"],
            ucret=veri.get("ucret", varsayilan["ucret"]),
            maliyet=veri.get("maliyet", varsayilan["maliyet"]),
            durum=veri.get("durum", DURUM_AKTIF),
            sure_saat=veri.get("sure_saat", 1),
        )

    def __str__(self):
        return (
            f"[{self.randevu_id:>2}] {self.musteri_adi:<20} | "
            f"{self.tarih} {self.saat} ({self.sure_saat} sa) | "
            f"{self.hizmet_turu:<27} | {self.ucret:>7.2f} TL | {self.durum}"
        )


def randevulari_yukle():
    """JSON dosyasından kayıtları okur; dosya yoksa veya hatalıysa boş liste döner."""
    if not DOSYA_YOLU.exists():
        return []
    try:
        with DOSYA_YOLU.open("r", encoding="utf-8") as f:
            veriler = json.load(f)
        return [SaglikRandevusu.from_dict(k) for k in veriler]
    except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError) as hata:
        print(f"[UYARI] Kayıtlar okunurken hata oluştu: {hata}")
        return []


def randevulari_kaydet(randevular):
    """Randevu listesini JSON dosyasına kaydeder."""
    try:
        with DOSYA_YOLU.open("w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in randevular], f, ensure_ascii=False, indent=4)
    except (OSError, TypeError) as hata:
        print(f"[HATA] Kayıtlar dosyaya yazılamadı: {hata}")

