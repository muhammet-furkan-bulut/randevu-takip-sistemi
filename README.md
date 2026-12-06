# Sağlıklı Yaşam Kompleksi - Randevu Takip Sistemi

Bu proje, sağlıklı yaşam kompleksi için Python ile geliştirilmiş terminal tabanlı bir randevu ve gelir takip sistemidir.

## Özellikler
- **Randevu Ekleme:** Müşteri adı, tarih, saat ve hizmet seçimi ile randevu oluşturur. Aynı gün ve saatte çakışan aktif randevulara izin vermez (her randevu 1 saatliktir).
- **Randevuları Listeleme:** Tüm randevuları düzenli tablo halinde gösterir.
- **Randevu Arama:** Müşteri adına göre randevu arar.
- **Randevu İptal / Tamamlama:** Aktif randevuları iptal eder veya tamamlandı olarak işaretler.
- **Gelir ve Kâr Analizi:** NumPy ile tamamlanan hizmetlerin ortalama ücretini, Pandas ile hizmet türlerine göre tamamlanan adet, toplam gelir ve net kârı hesaplar.
- **Kalıcı Kayıt:** Tüm veriler `randevular.json` dosyasında saklanır.

## Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
```bash
pip install -r requirements.txt
```

2. Programı başlatın:
```bash
python main.py
```
