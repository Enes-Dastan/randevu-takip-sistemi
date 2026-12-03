# Sağlıklı Yaşam Kompleksi - Randevu ve Gelir Takip Sistemi

Bu proje, **İleri Yazılım Teknikleri** dersi kapsamında Python ile geliştirilmiş, terminal üzerinden çalışan bir randevu ve gelir/kâr takip uygulamasıdır.

## Programın Amacı

Bir sağlıklı yaşam kompleksindeki müşteri randevularını saatlik dilimler halinde yönetmek, aynı gün ve saatte çakışan aktif randevuların oluşturulmasını engellemek, kayıtları JSON dosyasında kalıcı olarak saklamak ve tamamlanan hizmetlerden elde edilen gelir, kâr ve kâr yüzdesini **NumPy** ve **Pandas** kullanarak raporlamaktır.

## Özellikler

- **Randevu Ekle:** Müşteri adı, tarih, saat (09:00 - 20:00 arası 1 saatlik dilimler) ve hizmet seçimiyle yeni randevu oluşturur. Aynı gün ve saatte ikinci bir aktif randevu açılmasına izin vermez.
- **Randevuları Listele:** Kayıtlı tüm randevuları tarih ve saat sırasıyla ekranda listeler.
- **Randevu Ara:** Müşteri adına göre büyük/küçük harf ve Türkçe karakter duyarsız arama yapar.
- **Randevu İptal Et:** Seçilen aktif randevuyu iptal eder.
- **Randevu Tamamla:** Yapılan hizmeti tamamlandı olarak işaretler.
- **Gelir / Kâr Hesapla:**
  - Tamamlanan hizmetlerden elde edilen toplam geliri, net kârı ve genel kâr yüzdesini hesaplar.
  - **NumPy** (`np.mean`) ile tamamlanan hizmetlerin ortalama ücretini hesaplar.
  - **Pandas** (`groupby`) ile hizmet türlerine göre tamamlanan randevu sayısını, geliri, maliyeti, kârı ve kâr yüzdesini tablo halinde gösterir.

## Kullanılan Python Konuları

- **Fonksiyonlar:** Her işlem için ayrı fonksiyonlar (`randevu_ekle`, `randevulari_listele`, `randevu_ara`, `randevu_iptal_et`, `randevu_tamamla`, `gelir_kar_hesapla`).
- **OOP ve Kalıtım:** `TemelRandevu` üst sınıfından kalıtım alan `SaglikRandevusu` alt sınıfı.
- **Hata Kontrolü:** `try/except` blokları ve tarih/saat/giriş doğrulamaları.
- **JSON Kalıcılığı:** Veriler `randevular.json` dosyasında saklanır.
- **NumPy & Pandas:** Ortalama ücret ve hizmet bazlı gelir/kâr analizi.

## Dosyalar

- `main.py` — Uygulamanın tüm kaynak kodları ve terminal arayüzü
- `randevular.json` — 24 adet örnek randevu kaydı
- `README.md` — Proje açıklaması ve kullanım kılavuzu

## Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install numpy pandas
   ```

2. Programı çalıştırın:
   ```bash
   python main.py
   ```
