"""Sağlıklı Yaşam Kompleksi - Randevu ve Gelir Takip Sistemi."""

from datetime import datetime
import json
import os

import numpy as np
import pandas as pd

DOSYA_ADI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "randevular.json")

# Hizmet türleri: (ücret, maliyet)
HIZMETLER = {
    "1": ("Masaj", 1200, 400),
    "2": ("Spa & Sauna", 900, 300),
    "3": ("Pilates", 700, 200),
    "4": ("Diyetisyen", 1000, 250),
    "5": ("Yüzme", 600, 150),
}


class TemelRandevu:
    """Tüm randevular için temel bilgileri tutan ana sınıf."""

    def __init__(self, randevu_id, musteri_adi, tarih, saat, durum="Aktif"):
        self.randevu_id = randevu_id
        self.musteri_adi = musteri_adi
        self.tarih = tarih
        self.saat = saat
        self.durum = durum


class WellnessRandevu(TemelRandevu):
    """TemelRandevu sınıfından kalıtım alan sağlıklı yaşam randevu sınıfı."""

    def __init__(self, randevu_id, musteri_adi, tarih, saat, hizmet, ucret, maliyet, durum="Aktif"):
        super().__init__(randevu_id, musteri_adi, tarih, saat, durum)
        self.hizmet = hizmet
        self.ucret = ucret
        self.maliyet = maliyet

    def kar(self):
        return self.ucret - self.maliyet

    def sozluge_cevir(self):
        return {
            "id": self.randevu_id,
            "musteri_adi": self.musteri_adi,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet": self.hizmet,
            "ucret": self.ucret,
            "maliyet": self.maliyet,
            "durum": self.durum,
        }


def verileri_yukle():
    """JSON dosyasından randevuları okuyup nesne listesi döndürür."""
    if not os.path.exists(DOSYA_ADI):
        return []
    try:
        with open(DOSYA_ADI, "r", encoding="utf-8") as f:
            veriler = json.load(f)
        return [
            WellnessRandevu(
                v["id"],
                v["musteri_adi"],
                v["tarih"],
                v["saat"],
                v["hizmet"],
                v["ucret"],
                v["maliyet"],
                v["durum"],
            )
            for v in veriler
        ]
    except (json.JSONDecodeError, KeyError, OSError):
        print("Uyarı: Kayıt dosyası okunamadı, boş liste ile başlanıyor.")
        return []


def verileri_kaydet(randevular):
    """Randevu nesnelerini JSON dosyasına kaydeder."""
    try:
        with open(DOSYA_ADI, "w", encoding="utf-8") as f:
            json.dump([r.sozluge_cevir() for r in randevular], f, ensure_ascii=False, indent=2)
    except OSError as hata:
        print(f"Hata: Dosyaya kaydedilemedi ({hata}).")


def randevu_ekle(randevular):
    """Yeni randevu oluşturur; tarih, saat ve çakışma kontrolü yapar."""
    musteri = input("Müşteri adı: ").strip()
    if not musteri:
        print("Hata: Müşteri adı boş bırakılamaz.")
        return

    tarih = input("Tarih (GG.AA.YYYY): ").strip()
    try:
        datetime.strptime(tarih, "%d.%m.%Y")
    except ValueError:
        print("Hata: Geçersiz tarih formatı. Örnek: 15.12.2026")
        return

    saat = input("Saat (SS:00, örn. 14:00): ").strip()
    try:
        saat_obj = datetime.strptime(saat, "%H:%M")
        if saat_obj.minute != 0:
            print("Hata: Her randevu 1 saatliktir. Lütfen tam saat girin (örn. 14:00).")
            return
        saat = saat_obj.strftime("%H:%M")
    except ValueError:
        print("Hata: Geçersiz saat formatı. Örnek: 14:00")
        return

    # Aynı gün ve aynı saatte aktif randevu çakışma kontrolü
    for r in randevular:
        if r.tarih == tarih and r.saat == saat and r.durum == "Aktif":
            print(f"Uyarı: {tarih} {saat} için zaten aktif bir randevu var!")
            return

    print("\nHizmet Türleri:")
    for kod, (ad, ucret, _) in HIZMETLER.items():
        print(f"  {kod}. {ad} ({ucret} TL)")

    secim = input("Hizmet seçin (1-5): ").strip()
    if secim not in HIZMETLER:
        print("Hata: Geçersiz hizmet seçimi.")
        return

    hizmet, ucret, maliyet = HIZMETLER[secim]
    yeni_id = max((r.randevu_id for r in randevular), default=0) + 1
    yeni = WellnessRandevu(yeni_id, musteri, tarih, saat, hizmet, ucret, maliyet)
    randevular.append(yeni)
    verileri_kaydet(randevular)
    print(f"Randevu oluşturuldu (ID: {yeni_id}) -> {musteri} | {tarih} {saat} | {hizmet}")


def randevulari_listele(randevular):
    """Kayıtlı tüm randevuları ekranda gösterir."""
    if not randevular:
        print("Kayıtlı randevu bulunmuyor.")
        return
    print(f"\n{'ID':<4} {'Müşteri':<20} {'Tarih':<12} {'Saat':<7} {'Hizmet':<14} {'Ücret':<8} {'Durum'}")
    print("-" * 78)
    for r in randevular:
        print(f"{r.randevu_id:<4} {r.musteri_adi:<20} {r.tarih:<12} {r.saat:<7} {r.hizmet:<14} {r.ucret:<8} {r.durum}")


def randevu_ara(randevular):
    """Müşteri adına göre randevuları arar."""
    aranan = input("Aranacak müşteri adı: ").strip().lower()
    if not aranan:
        print("Hata: Arama metni boş olamaz.")
        return
    bulunanlar = [r for r in randevular if aranan in r.musteri_adi.lower()]
    if not bulunanlar:
        print("Eşleşen randevu bulunamadı.")
        return
    randevulari_listele(bulunanlar)


def _id_ile_randevu_bul(randevular, islem_adi):
    """Kullanıcıdan ID alıp ilgili randevuyu döndüren yardımcı fonksiyon."""
    try:
        hedef_id = int(input(f"{islem_adi} istediğiniz randevu ID: ").strip())
    except ValueError:
        print("Hata: Geçerli bir sayısal ID girmelisiniz.")
        return None
    for r in randevular:
        if r.randevu_id == hedef_id:
            return r
    print("Hata: Bu ID'ye sahip randevu bulunamadı.")
    return None


def randevu_iptal_et(randevular):
    """Seçilen aktif randevuyu iptal eder."""
    r = _id_ile_randevu_bul(randevular, "İptal etmek")
    if r is None:
        return
    if r.durum != "Aktif":
        print(f"Uyarı: Bu randevu zaten '{r.durum}' durumunda.")
        return
    r.durum = "İptal"
    verileri_kaydet(randevular)
    print(f"ID {r.randevu_id} randevusu iptal edildi.")


def randevu_tamamla(randevular):
    """Seçilen aktif randevuyu tamamlandı olarak işaretler."""
    r = _id_ile_randevu_bul(randevular, "Tamamlamak")
    if r is None:
        return
    if r.durum != "Aktif":
        print(f"Uyarı: Bu randevu zaten '{r.durum}' durumunda.")
        return
    r.durum = "Tamamlandı"
    verileri_kaydet(randevular)
    print(f"ID {r.randevu_id} randevusu tamamlandı olarak işaretlendi.")


def gelir_kar_hesapla(randevular):
    """NumPy ile ortalama ücreti, Pandas ile hizmet bazlı gelir/kâr tablosunu hesaplar."""
    tamamlananlar = [r for r in randevular if r.durum == "Tamamlandı"]
    if not tamamlananlar:
        print("Henüz tamamlanmış randevu bulunmuyor.")
        return

    ucretler = np.array([r.ucret for r in tamamlananlar])
    maliyetler = np.array([r.maliyet for r in tamamlananlar])
    toplam_gelir = float(np.sum(ucretler))
    toplam_maliyet = float(np.sum(maliyetler))
    toplam_kar = toplam_gelir - toplam_maliyet
    kar_yuzdesi = (toplam_kar / toplam_gelir) * 100
    ortalama_ucret = float(np.mean(ucretler))

    print("\n--- Genel Gelir ve Kâr Özeti ---")
    print(f"Tamamlanan Randevu Sayısı : {len(tamamlananlar)}")
    print(f"Toplam Gelir              : {toplam_gelir:.2f} TL")
    print(f"Toplam Maliyet            : {toplam_maliyet:.2f} TL")
    print(f"Net Kâr                   : {toplam_kar:.2f} TL")
    print(f"Kâr Yüzdesi               : %{kar_yuzdesi:.2f}")
    print(f"Ortalama Ücret (NumPy)    : {ortalama_ucret:.2f} TL")

    df = pd.DataFrame([
        {"Hizmet": r.hizmet, "Gelir": r.ucret, "Kâr": r.kar()}
        for r in tamamlananlar
    ])
    ozet = df.groupby("Hizmet").agg(
        Tamamlanan=("Hizmet", "count"),
        Toplam_Gelir=("Gelir", "sum"),
        Toplam_Kar=("Kâr", "sum"),
    )
    print("\n--- Hizmet Türüne Göre Analiz (Pandas) ---")
    print(ozet.to_string())


def menu():
    """Ana terminal menüsünü çalıştırır."""
    randevular = verileri_yukle()
    secenekler = {
        "1": randevu_ekle,
        "2": randevulari_listele,
        "3": randevu_ara,
        "4": randevu_iptal_et,
        "5": randevu_tamamla,
        "6": gelir_kar_hesapla,
    }

    while True:
        print("\n=== SAĞLIKLI YAŞAM KOMPLEKSİ RANDEVU SİSTEMİ ===")
        print("1. Randevu Ekle")
        print("2. Randevuları Listele")
        print("3. Randevu Ara")
        print("4. Randevu İptal Et")
        print("5. Randevu Tamamla")
        print("6. Gelir / Kâr Hesapla")
        print("0. Çıkış")

        secim = input("Seçiminiz: ").strip()
        if secim == "0":
            print("Programdan çıkılıyor...")
            break
        elif secim in secenekler:
            secenekler[secim](randevular)
        else:
            print("Hata: Lütfen menüden geçerli bir rakam (0-6) girin.")


if __name__ == "__main__":
    menu()
