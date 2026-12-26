# -*- coding: utf-8 -*-
"""
kisi_birlestirme.py

boyut_atama.py'nin ürettiği (satır = alt cümle fragmanı) çıktısını, NİTEL
ANALİZ (MAXQDA'ya aktarım) için satır = KİŞİ (Sıra No) olacak şekilde
yeniden şekillendirir.

KULLANICI KARARLARI (2026-10-02):
- Çıktı satırının İLK KISIMLARI (kişi-sabiti alanlar) değişmeden kalır:
  Sıra No, bolge, op, sezon, yil, mp.
  NOT: "yr" sütunu BİLEREK bu listeye DAHİL EDİLMEDİ - incelemede görüldü
  ki bu sütun kişi sabiti DEĞİL, her satırda "Orijinal Cümle" ile birebir
  AYNI metni taşıyor (yani cümle başına değişiyor). Aggregasyonda tek bir
  "değişmeyen" değeri olmadığı için taşınması anlamsız - içeriği zaten
  aşağıdaki "Ana Cümle" sütununda eksiksiz yer alıyor.
- "Ana Cümle": o kişinin TÜM cümlelerinin (Cümle No sırasına göre,
  tekilleştirilmiş) birleştirilmiş hali - kişinin orijinal yorumunun
  TAMAMINI yeniden oluşturur.
- Yedi boyut sütunu (Personel/ücret/temizlik/odakonforu/rekreasyon/
  yiyecek içecek/otel genel): o kişinin TÜM alt-cümle fragmanlarından bu
  boyuta atanmış olanların HEPSİ, " | " ile ayrılarak AYNI hücrede
  birleştirilir.
  AYIRICI KARARI (kullanıcıyla birlikte netleştirildi): " | " seçildi.
  Virgül/nokta elenmişti çünkü cümlelerin kendi içinde zaten geçiyor,
  karışırdı. Aynı hücrede alt alta (satır içi/newline) yazmak yerine " | "
  tercih edildi çünkü: (1) proje zaten V32'de (boşluksuz nokta bölme) aynı
  sütuna düşen birden fazla parçayı AYNI ayraçla birleştiriyor - tutarlı;
  (2) MAXQDA'nın kendi yardım sayfaları (maxqda.com/help) bir Excel
  sütununun ya "kodlanabilir metin" ya "değişken" ya da ikisi birden
  olarak içe aktarılabildiğini belirtiyor, ama hücre içi satır sonlarının
  (çok satırlı hücre) içe aktarımda nasıl ele alındığını AÇIKÇA
  belgelemiyor - değişken olarak içe aktarılan sütunlar MAXQDA'da
  tablo/ızgara (SPSS tarzı) görünümünde gösteriliyor ve bu tür ızgaralarda
  çok satırlı içerik iyi belgelenmiş/desteklenmiş değil. Tek satır " | "
  ayracı HER İKİ içe aktarma modunda (kodlanabilir metin / değişken) de
  sorunsuz çalışıyor, yani daha güvenli/taşınabilir seçenek bu.
- İncelenecek/Teşhis gibi tanı sütunları bu çıktıya DAHİL EDİLMEDİ -
  kullanıcı sadece "ana cümle + yedi boyut" istedi; gerekirse ayrıca
  eklenebilir.

Girdi, boyut_atama.py'nin ürettiği xlsx'tir; büyük veri setlerinde (tam
veri: 1,47M-2,7M satır) birden fazla sayfaya bölünmüş olabilir
(boyut_atama.py'nin kendi docstring'inde belirtildiği gibi) - bu script
TÜM sayfaları sırayla okur, aynı Sıra No farklı sayfalara düşmüş olsa bile
doğru şekilde aynı kişide birleştirir.

KULLANIM:
    python kisi_birlestirme.py <girdi_boyutayirma.xlsx> <cikti_kisi_bazinda.xlsx>
"""
import sys
from openpyxl import Workbook, load_workbook

# Kişi-sabiti olarak taşınacak alanlar - "yr" BİLEREK dışarıda, bkz.
# modül başındaki not.
KISI_SABIT_SUTUNLARI = ["bolge", "op", "sezon", "yil", "mp"]
BOYUT_SUTUNLARI = ["Personel", "ücret", "temizlik", "odakonforu",
                   "rekreasyon", "yiyecek içecek", "otel genel"]
AYIRICI = " | "


def _cumle_no_anahtari(deger):
    """Cümle No sayısal da gelebilir, metinsel de - güvenli sıralama için
    sayısalları önce, metinsel/bilinmeyenleri (orijinal sırayla tutarlı
    olacak şekilde) sonra koyan bir anahtar üretir."""
    try:
        return (0, float(deger))
    except (TypeError, ValueError):
        return (1, str(deger))


def birlestir(girdi_dosyasi, cikti_dosyasi):
    wb = load_workbook(girdi_dosyasi, read_only=True, data_only=True)

    kisiler = {}
    sira_ilk_gorulme = []
    toplam_fragman = 0

    for sayfa_adi in wb.sheetnames:
        ws = wb[sayfa_adi]
        rows = ws.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            continue
        idx = {h: i for i, h in enumerate(headers)}

        gerekli = ["Sıra No", "Cümle No", "Orijinal Cümle"] + KISI_SABIT_SUTUNLARI
        eksik = [g for g in gerekli if g not in idx]
        if eksik:
            raise ValueError(
                f"'{sayfa_adi}' sayfasında beklenen sütun(lar) bulunamadı: "
                f"{eksik}. Girdi dosyasının boyut_atama.py çıktısı olduğundan "
                f"emin olun."
            )
        boyut_idx = {b: idx[b] for b in BOYUT_SUTUNLARI if b in idx}

        for r in rows:
            if r is None or all(v is None for v in r):
                continue
            sira = r[idx["Sıra No"]]
            if sira is None:
                continue
            toplam_fragman += 1

            if sira not in kisiler:
                kisiler[sira] = {
                    "sabitler": {s: r[idx[s]] for s in KISI_SABIT_SUTUNLARI},
                    "cumleler": {},
                    "boyutlar": {b: [] for b in BOYUT_SUTUNLARI},
                }
                sira_ilk_gorulme.append(sira)
            kisi = kisiler[sira]

            cumle_no = r[idx["Cümle No"]]
            orijinal = r[idx["Orijinal Cümle"]]
            if cumle_no is not None and orijinal:
                kisi["cumleler"].setdefault(cumle_no, orijinal)

            for boyut, bidx in boyut_idx.items():
                deger = r[bidx]
                if deger:
                    kisi["boyutlar"][boyut].append(str(deger))

    out_wb = Workbook()
    out_ws = out_wb.active
    out_ws.title = "KisiBazinda"
    basliklar = ["Sıra No"] + KISI_SABIT_SUTUNLARI + ["Ana Cümle"] + BOYUT_SUTUNLARI
    out_ws.append(basliklar)

    for sira in sira_ilk_gorulme:
        kisi = kisiler[sira]
        cumle_no_sirali = sorted(kisi["cumleler"].keys(), key=_cumle_no_anahtari)
        ana_cumle = " ".join(kisi["cumleler"][c] for c in cumle_no_sirali)

        satir = [sira] + [kisi["sabitler"][s] for s in KISI_SABIT_SUTUNLARI] + [ana_cumle]
        for boyut in BOYUT_SUTUNLARI:
            parcalar = kisi["boyutlar"][boyut]
            satir.append(AYIRICI.join(parcalar) if parcalar else None)
        out_ws.append(satir)

    out_wb.save(cikti_dosyasi)
    print(f"Girdi: {toplam_fragman:,} fragman satırı okundu.")
    print(f"Çıktı: {len(sira_ilk_gorulme):,} kişi (satır) olarak "
          f"'{cikti_dosyasi}' dosyasına yazıldı.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Kullanım: python kisi_birlestirme.py <girdi_boyutayirma.xlsx> "
              "<cikti_kisi_bazinda.xlsx>")
        sys.exit(1)
    birlestir(sys.argv[1], sys.argv[2])
