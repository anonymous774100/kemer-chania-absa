# -*- coding: utf-8 -*-
"""
PARÇALARI BİRLEŞTİRME SCRIPT'İ
================================
alt_cumle_bolme.py'nin V31 sürümüyle "devam modu + yeni/boş dosya" numarası
kullanılarak parça parça (s4_1, s4_2, ... s4_8) üretilmiş çıktı dosyalarını,
sütun İSİMLERİNE göre eşleştirerek TEK bir sonuc4.xlsx'te birleştirir.

Excel'in "kopyala/yapıştır" işlemindeki "boyutlar aynı değil" hatasına HİÇ
takılmaz, çünkü hücre kopyalamak yerine her satırı yeniden, doğru sütun
sırasına göre yazıyor - sütun sırası dosyadan dosyaya farklı olsa bile.

KULLANIM:
  1) Aşağıdaki PARCA_DOSYALARI listesine, parçaların TAM yollarını,
     DOĞRU SIRAYLA (s4_1, s4_2, ... en son parça en sonda) yaz.
  2) CIKTI_DOSYASI'nı (nihai, birleşmiş dosyanın adını) kontrol et.
  3) Terminalde çalıştır:  py -3.10 parcalari_birlestir.py
"""

import os
import time
from openpyxl import Workbook, load_workbook

# Kaç satırda bir ilerleme mesajı yazdırılsın (main script'teki
# ILERLEME_ARALIGI ile aynı mantık - sadece görünürlük için, işlemi
# yavaşlatmaz).
ILERLEME_ARALIGI = 20_000

# --- 1) BURAYI DOLDUR: parça dosyalarının TAM yolu, doğru sırayla ---
KLASOR = r"C:\absa\seg"
PARCA_DOSYALARI = [
    fr"{KLASOR}\s4_1.xlsx",
    fr"{KLASOR}\s4_2.xlsx",
    fr"{KLASOR}\s4_3.xlsx",
    fr"{KLASOR}\s4_4.xlsx",
    fr"{KLASOR}\s4_5.xlsx",
    fr"{KLASOR}\s4_6.xlsx",
    fr"{KLASOR}\s4_7.xlsx",
    fr"{KLASOR}\s4_8.xlsx",
]

# --- 2) Nihai birleşmiş dosya nereye yazılsın ---
CIKTI_DOSYASI = fr"{KLASOR}\sonuc4_BIRLESIK.xlsx"

# Excel'in sayfa başına satır limitine (1.048.576) karşı güvenlik payı -
# bkz. alt_cumle_bolme.py'deki aynı isimli mantık.
EXCEL_SATIR_LIMITI = 1_000_000


def sayfalardaki_veri_satirlari(yol):
    """Bir xlsx dosyasındaki TÜM sayfalardan (varsa birden fazla), her
    birinin kendi başlık satırını ayrı ayrı okuyup (başlık, veri_satirlari)
    ikilileri üretir - tek bir dosyanın içinde bile birden fazla sayfa
    olabileceği ihtimaline karşı (EXCEL_SATIR_LIMITI aşılmışsa)."""
    wb = load_workbook(yol, data_only=True, read_only=True)
    for ws in wb.worksheets:
        sayfa_toplam_satir = max(0, ws.max_row - 1)
        rows = ws.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            continue
        yield ws.title, headers, rows, sayfa_toplam_satir
    wb.close()


def main():
    for yol in PARCA_DOSYALARI:
        if not os.path.exists(yol):
            print(f"[HATA] Dosya bulunamadı: {yol}")
            print("Lütfen PARCA_DOSYALARI listesindeki yolları kontrol edin.")
            return

    print("=" * 70)
    print(f"{len(PARCA_DOSYALARI)} parça dosyası birleştirilecek:")
    for yol in PARCA_DOSYALARI:
        print(f"  - {yol}")
    print("=" * 70)

    # Kanonik (referans) başlık sırası - İLK dosyanın İLK sayfasının kendi
    # başlık satırı, OLDUĞU GİBİ (Bölme Notu dahil, nerede olursa olsun).
    # Sonraki her dosya/sayfa, KENDİ başlıklarını bu listeyle İSİM bazında
    # eşleştirir - pozisyon/sıra varsayımı YOK, bu yüzden "Bölme Notu" veya
    # başka bir sütun farklı sırada olsa bile veri kaybı olmaz.
    # write_only (akış) modu: openpyxl'in çok büyük dosyalar için tasarlanmış
    # hızlı/az bellek kullanan modu. İzole testle doğrulandı: 1.570.000
    # satırlık bir işte normal mod ~97 sn (append 27.6 sn + save 69.6 sn)
    # sürerken, write_only ~76.5 sn sürdü (append 70.3 sn + save 6.2 sn) -
    # ayrıca bellek kullanımı da normal modun çok altında kalıyor, bu da
    # senin gördüğün "bellek sürekli büyüyor" durumunu ortadan kaldırıyor.
    kanonik_basliklar = None
    wb_cikti = Workbook(write_only=True)
    ws_cikti = wb_cikti.create_sheet(title="Sayfa1")
    cikti_sayfa_sayaci = 1
    cikti_satir_sayaci = 0  # write_only modda max_row yok, kendimiz sayıyoruz

    def yeni_sayfa_ac():
        nonlocal ws_cikti, cikti_sayfa_sayaci, cikti_satir_sayaci
        cikti_sayfa_sayaci += 1
        ws_cikti = wb_cikti.create_sheet(title=f"Sayfa{cikti_sayfa_sayaci}")
        ws_cikti.append(list(kanonik_basliklar))
        cikti_satir_sayaci = 1

    def satir_yaz(satir):
        nonlocal cikti_satir_sayaci
        if cikti_satir_sayaci >= EXCEL_SATIR_LIMITI:
            yeni_sayfa_ac()
            print(f"[BİLGİ] Çıktı sayfası {EXCEL_SATIR_LIMITI} satır "
                  f"limitine ulaştı, yeni sayfaya geçildi.")
        ws_cikti.append(satir)
        cikti_satir_sayaci += 1

    toplam_yazilan = 0
    baslangic_zamani = time.time()

    for parca_no, yol in enumerate(PARCA_DOSYALARI, start=1):
        print(f"\n[BİLGİ] ({parca_no}/{len(PARCA_DOSYALARI)}) işleniyor: {yol}")
        print(f"[BİLGİ] Dosya açılıyor (büyük dosyalarda bu adım birkaç "
              f"dakika sürebilir, sabırla bekleyin)...")
        for sayfa_adi, headers, rows, sayfa_toplam_satir in sayfalardaki_veri_satirlari(yol):
            veri_basliklari = list(headers)
            print(f"[BİLGİ] '{sayfa_adi}' sayfası açıldı, "
                  f"{sayfa_toplam_satir} veri satırı işlenecek.")

            if kanonik_basliklar is None:
                kanonik_basliklar = veri_basliklari
                ws_cikti.append(list(kanonik_basliklar))
                cikti_satir_sayaci += 1
                print(f"[BİLGİ] Kanonik (referans) başlıklar bu dosyadan "
                      f"('{sayfa_adi}' sayfası) alındı: {kanonik_basliklar}")

            # BU dosyanın/sayfanın sütunlarını, İSİMLERİNE göre kanonik
            # sıraya eşleştiriyoruz - sıraları farklı olsa bile sorun
            # olmuyor, Excel'in "boyut" şikayeti tekrar etmiyor.
            eslesme = []
            eksikler = []
            for ad in kanonik_basliklar:
                if ad in veri_basliklari:
                    eslesme.append(veri_basliklari.index(ad))
                else:
                    eslesme.append(None)
                    eksikler.append(ad)
            fazlalar = [ad for ad in veri_basliklari if ad not in kanonik_basliklar]

            if eksikler:
                print(f"[UYARI] '{yol}' / '{sayfa_adi}' sayfasında kanonik "
                      f"sütunlardan eksik olanlar (boş bırakılacak): {eksikler}")
            if fazlalar:
                print(f"[UYARI] '{yol}' / '{sayfa_adi}' sayfasında kanonikte "
                      f"OLMAYAN fazladan sütunlar var (atlanacak): {fazlalar}")

            sayfa_satir = 0
            for row in rows:
                row = list(row)
                yeni_satir = [
                    (row[i] if i is not None and i < len(row) else None)
                    for i in eslesme
                ]
                satir_yaz(yeni_satir)
                sayfa_satir += 1
                toplam_yazilan += 1

                if sayfa_satir % ILERLEME_ARALIGI == 0:
                    gecen_sn = time.time() - baslangic_zamani
                    yuzde = (100 * sayfa_satir / sayfa_toplam_satir
                              if sayfa_toplam_satir else 0)
                    print(f"  [İLERLEME] '{sayfa_adi}': {sayfa_satir}/"
                          f"{sayfa_toplam_satir} satır (%{yuzde:.1f}) - "
                          f"toplamda {toplam_yazilan} satır yazıldı, "
                          f"{gecen_sn/60:.1f} dk geçti.")

            print(f"  '{sayfa_adi}' sayfasından {sayfa_satir} satır aktarıldı "
                  f"(toplam: {toplam_yazilan}).")

    print(f"\n[BİLGİ] Tüm satırlar okundu, dosyaya kaydediliyor "
          f"(bu adım da büyük dosyalarda biraz sürebilir)...")
    wb_cikti.save(CIKTI_DOSYASI)
    toplam_sn = time.time() - baslangic_zamani
    print("\n" + "=" * 70)
    print(f"BİTTİ - toplam {toplam_yazilan} satır birleştirildi "
          f"({toplam_sn/60:.1f} dk sürdü).")
    print(f"Çıktı -> {CIKTI_DOSYASI}")


if __name__ == "__main__":
    main()
