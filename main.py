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


def turkce_kucult(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower().strip()


def tarih_dogrula(tarih_str):
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(tarih_str.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def saat_dogrula(saat_str):
    temiz = saat_str.strip()
    if temiz.isdigit():
        saat = int(temiz)
        return f"{saat:02d}:00" if 9 <= saat <= 20 else None
    try:
        zaman = datetime.strptime(temiz, "%H:%M")
        if zaman.minute == 0 and 9 <= zaman.hour <= 20:
            return zaman.strftime("%H:%M")
    except ValueError:
        pass
    return None


def cakisma_var_mi(randevular, tarih, saat):
    return any(
        r.tarih == tarih and r.saat == saat and r.durum == DURUM_AKTIF
        for r in randevular
    )


def tablo_yazdir(randevular, baslik):
    print("\n" + "=" * 100)
    print(f" {baslik} ({len(randevular)} kayıt)")
    print("=" * 100)
    if not randevular:
        print(" Gösterilecek kayıt bulunamadı.")
    else:
        for r in sorted(randevular, key=lambda x: (x.tarih, x.saat, x.randevu_id)):
            print(f" {r}")
    print("=" * 100)


def randevu_ekle(randevular):
    print("\n--- YENİ RANDEVU EKLE ---")
    musteri_adi = input("Müşteri Adı Soyadı: ").strip()
    if len(musteri_adi) < 2:
        print("[UYARI] Müşteri adı en az 2 karakter olmalıdır.")
        return

    tarih = tarih_dogrula(input("Tarih (YYYY-AA-GG veya GG.AA.YYYY): "))
    if tarih is None:
        print("[UYARI] Geçersiz tarih formatı! Örn: 2026-12-10 veya 10.12.2026")
        return

    saat = saat_dogrula(input("Saat (09:00 - 20:00 arası saat başı, örn 14:00): "))
    if saat is None:
        print("[UYARI] Randevular 09:00 - 20:00 arasında 1 saatlik tam saat dilimlerinde alınır.")
        return

    if cakisma_var_mi(randevular, tarih, saat):
        print(f"[UYARI] {tarih} {saat} için zaten aktif bir randevu mevcut!")
        return

    hizmet_listesi = list(HIZMETLER.keys())
    print("\nHizmetler:")
    for i, ad in enumerate(hizmet_listesi, start=1):
        print(f"  {i}. {ad:<30} ({HIZMETLER[ad]['ucret']:.2f} TL)")

    try:
        secim = int(input("Hizmet numarası seçiniz: ").strip())
        if not (1 <= secim <= len(hizmet_listesi)):
            print("[UYARI] Geçerli bir hizmet numarası giriniz.")
            return
    except ValueError:
        print("[UYARI] Lütfen sayısal bir değer giriniz.")
        return

    hizmet = hizmet_listesi[secim - 1]
    yeni_id = max((r.randevu_id for r in randevular), default=0) + 1
    yeni = SaglikRandevusu(
        randevu_id=yeni_id,
        musteri_adi=musteri_adi,
        tarih=tarih,
        saat=saat,
        hizmet_turu=hizmet,
        ucret=HIZMETLER[hizmet]["ucret"],
        maliyet=HIZMETLER[hizmet]["maliyet"],
    )
    randevular.append(yeni)
    randevulari_kaydet(randevular)
    print(f"[BAŞARILI] Randevu eklendi -> {yeni}")


def randevulari_listele(randevular):
    tablo_yazdir(randevular, "TÜM RANDEVULAR")


def randevu_ara(randevular):
    aranan = input("\nAranacak Müşteri Adı: ").strip()
    if not aranan:
        print("[UYARI] Arama için bir isim girmelisiniz.")
        return
    sorgu = turkce_kucult(aranan)
    sonuclar = [r for r in randevular if sorgu in turkce_kucult(r.musteri_adi)]
    tablo_yazdir(sonuclar, f"'{aranan}' ARAMA SONUÇLARI")


def aktif_randevu_guncelle(randevular, islem_turu):
    aktifler = [r for r in randevular if r.durum == DURUM_AKTIF]
    if not aktifler:
        print("[BİLGİ] İşlem yapılabilecek aktif randevu bulunmuyor.")
        return

    baslik = "İPTAL EDİLEBİLECEK RANDEVULAR" if islem_turu == "iptal" else "TAMAMLANABİLECEK RANDEVULAR"
    tablo_yazdir(aktifler, baslik)

    try:
        hedef_id = int(input("Randevu ID giriniz: ").strip())
    except ValueError:
        print("[UYARI] Randevu ID sayısal olmalıdır.")
        return

    randevu = next((r for r in randevular if r.randevu_id == hedef_id), None)
    if randevu is None:
        print(f"[UYARI] ID {hedef_id} bulunamadı.")
        return

    basarili = randevu.iptal_et() if islem_turu == "iptal" else randevu.tamamla()
    if not basarili:
        print(f"[UYARI] Bu randevu zaten '{randevu.durum}' durumunda.")
        return

    randevulari_kaydet(randevular)
    print(f"[BAŞARILI] ID {hedef_id} ({randevu.musteri_adi}) -> {randevu.durum}")


def randevu_iptal_et(randevular):
    aktif_randevu_guncelle(randevular, "iptal")


def randevu_tamamla(randevular):
    aktif_randevu_guncelle(randevular, "tamamla")


def gelir_kar_hesapla(randevular):
    tamamlananlar = [r for r in randevular if r.durum == DURUM_TAMAMLANDI]
    print("\n" + "=" * 85)
    print(" GELİR VE KÂR RAPORU")
    print("=" * 85)

    if not tamamlananlar:
        print(" Henüz tamamlanmış randevu bulunmamaktadır.")
        print("=" * 85)
        return

    # NumPy ile tamamlanan hizmetlerin ortalama ücretini hesaplama
    ortalama_ucret = float(np.mean(np.array([r.ucret for r in tamamlananlar], dtype=float)))

    # Pandas ile hizmet türlerine göre gelir ve kâr tablosu oluşturma
    df = pd.DataFrame(
        [
            {
                "Hizmet Türü": r.hizmet_turu,
                "Ücret": r.ucret,
                "Maliyet": r.maliyet,
                "Kâr": r.kar_hesapla(),
            }
            for r in tamamlananlar
        ]
    )

    ozet_tablo = (
        df.groupby("Hizmet Türü", as_index=False)
        .agg(
            Adet=("Ücret", "count"),
            Gelir=("Ücret", "sum"),
            Maliyet=("Maliyet", "sum"),
            Kar=("Kâr", "sum"),
        )
        .sort_values(by="Gelir", ascending=False)
    )
    ozet_tablo["Kâr (%)"] = ((ozet_tablo["Kar"] / ozet_tablo["Gelir"]) * 100).round(2)

    toplam_gelir = float(df["Ücret"].sum())
    toplam_kar = float(df["Kâr"].sum())
    kar_yuzdesi = (toplam_kar / toplam_gelir) * 100 if toplam_gelir > 0 else 0.0

    print(f" Tamamlanan Randevu Sayısı      : {len(tamamlananlar)}")
    print(f" Toplam Gelir                   : {toplam_gelir:,.2f} TL")
    print(f" Toplam Net Kâr                 : {toplam_kar:,.2f} TL")
    print(f" Genel Kâr Yüzdesi              : %{kar_yuzdesi:.2f}")
    print(f" Ortalama Hizmet Ücreti (NumPy) : {ortalama_ucret:,.2f} TL")
    print("-" * 85)
    print(" Hizmet Türüne Göre Dağılım (Pandas):\n")
    print(ozet_tablo.to_string(index=False))
    print("=" * 85)


def menuyu_goster():
    print("\n" + "=" * 46)
    print("  SAĞLIKLI YAŞAM KOMPLEKSİ - RANDEVU SİSTEMİ")
    print("=" * 46)
    print("  1. Randevu Ekle")
    print("  2. Randevuları Listele")
    print("  3. Randevu Ara (Müşteri Adına Göre)")
    print("  4. Randevu İptal Et")
    print("  5. Randevu Tamamla")
    print("  6. Gelir / Kâr Hesapla")
    print("  0. Çıkış")
    print("=" * 46)


def uygulamayi_calistir():
    randevular = randevulari_yukle()
    print(f"[SİSTEM] {len(randevular)} randevu kaydı yüklendi.")

    while True:
        menuyu_goster()
        try:
            secim = input("Seçiminiz (0-6): ").strip()
            if secim == "1":
                randevu_ekle(randevular)
            elif secim == "2":
                randevulari_listele(randevular)
            elif secim == "3":
                randevu_ara(randevular)
            elif secim == "4":
                randevu_iptal_et(randevular)
            elif secim == "5":
                randevu_tamamla(randevular)
            elif secim == "6":
                gelir_kar_hesapla(randevular)
            elif secim == "0":
                randevulari_kaydet(randevular)
                print("Veriler kaydedildi. İyi günler!")
                break
            else:
                print("[UYARI] Lütfen 0 ile 6 arasında geçerli bir seçim yapınız.")
        except (EOFError, KeyboardInterrupt):
            print("\n[BİLGİ] Program kapatılıyor...")
            randevulari_kaydet(randevular)
            break


if __name__ == "__main__":
    uygulamayi_calistir()
