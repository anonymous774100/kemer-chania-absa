# -*- coding: utf-8 -*-
"""
nokta_on_bolme.py

AMAC
----
kaynakboyut.xlsx'teki satirlarin (olcum sonucu) %1.7'si ("yr" hucresi)
hala birden fazla cumle iceriyor (26,310 / 1,574,047 satir). debug_c_13.py
ve turevleri (CSEGV8/CSEGV9/V10-V14) bu varsayimla calisiyor: her satir
ZATEN tek cumle. Bu script, debug_c_13.py'nin kendisine HIC DOKUNMADAN,
ondan ONCE calisan bagimsiz bir on-isleme adimidir:

  1. kaynakboyut.xlsx'in TUM sayfalarini okur.
  2. Her satirin "yr" hucresini, noktalama + buyuk harf sezgisiyle
     cumlelere ayirir (ondalik sayilari / kisaltmalari yanlislikla
     bolmemeye calisir).
  3. Tek cumle iceren satirlari OLDUGU GIBI yazar (degisiklik yok).
  4. Birden fazla cumle iceren satirlari birden fazla satira boler;
     "Cumle No" sutununu ondalikli alt-numaralarla gunceller
     (ornek: "5" -> "5.0", "5.1") boylece sira korunur ve
     kisi_birlestirme.py'nin float() tabanli siralamasiyla uyumlu kalir.
  5. Sonucu yeni bir xlsx'e yazar - bu dosya debug_c_13.py'nin
     GIRIS_DOSYASI'si olarak kullanilacak.

KULLANIM
--------
    python nokta_on_bolme.py <girdi_kaynakboyut.xlsx> <cikti_dosyasi.xlsx>
"""
import re
import sys
from openpyxl import load_workbook, Workbook


# V2 DEGISIKLIK (kullanici talebi, 2026-10-10): "bosluk + buyuk harf"
# sarti KALDIRILDI - kullanici gercek veride noktadan sonra bosluk
# OLMAYABILECEGINI (kuralsiz yazim) belirtti. Artik HER '.'/'!'/'?'/'…'
# isaretinden HEMEN SONRA bolunuyor, bosluk/buyuk harf sarti aranmiyor.
# TEK istisna: iki RAKAM arasindaki nokta (ondalik sayi, ornek "1.40")
# gercek cumle siniri SAYILMAZ - bu olmadan "1.40 cm" gibi degerler
# yanlislikla "1" ve "40 cm" diye bolunurdu.
_CUMLE_SONU_KARAKTERLER = set(".!?…")


def norm(value):
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).replace("\r", " ").replace("\n", " ")).strip()


def nokta_ile_cumlelere_ayir(text):
    """Bir hucre metnini cumle sonu noktalamasina (./!/?/…) gore ayirir.

    Bosluk olsun olmasin HER isaretten hemen sonra boler (kullanici
    talebi - metinde kuralsiz/bosluksuz noktalama olabilir). Ardisik
    bitis isaretleri ("...", "?!") TEK bir sinir sayilir. Tek istisna:
    iki rakam arasindaki nokta (ondalik sayi, "1.40") BOLUNMEZ.

    Tek cumleyse (ya da hic noktalama yoksa) TEK elemanli liste doner.
    """
    text = norm(text)
    if not text:
        return [text]

    parcalar = []
    mevcut = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        mevcut.append(ch)

        if ch in _CUMLE_SONU_KARAKTERLER:
            # Ondalik sayi istisnasi: nokta, iki rakam arasindaysa
            # gercek cumle siniri degildir.
            if (
                ch == "."
                and i > 0
                and i + 1 < n
                and text[i - 1].isdigit()
                and text[i + 1].isdigit()
            ):
                i += 1
                continue

            # Ardisik bitis isaretlerini ("...", "?!", "!..") ayni
            # sinira dahil et - her biri icin ayri bolme yapma.
            j = i + 1
            while j < n and text[j] in _CUMLE_SONU_KARAKTERLER:
                mevcut.append(text[j])
                j += 1

            parca = norm("".join(mevcut))
            if parca:
                parcalar.append(parca)
            mevcut = []
            i = j
            continue

        i += 1

    if mevcut:
        kalan = norm("".join(mevcut))
        if kalan:
            parcalar.append(kalan)

    parcalar = [p for p in parcalar if p]
    return parcalar if parcalar else [text]


def cumle_no_alt_numara(orijinal_deger, alt_indeks):
    """orijinal 'Cumle No' degerini alt_indeks (0,1,2...) ile ondalikli
    alt-numaraya cevirir. Sayisal degilse (beklenmedik durum) oldugu gibi
    + "." + alt_indeks olarak donup kullaniciya gorunur birakir."""
    try:
        taban = float(orijinal_deger)
    except (TypeError, ValueError):
        return f"{orijinal_deger}.{alt_indeks}"
    if taban == int(taban):
        taban_metin = str(int(taban))
    else:
        taban_metin = str(taban)
    return f"{taban_metin}.{alt_indeks}"


def main():
    if len(sys.argv) != 3:
        print("Kullanim: python nokta_on_bolme.py <girdi.xlsx> <cikti.xlsx>")
        sys.exit(1)

    girdi_dosyasi, cikti_dosyasi = sys.argv[1], sys.argv[2]

    print(f"Girdi dosyasi aciliyor: {girdi_dosyasi}", flush=True)
    try:
        wb = load_workbook(girdi_dosyasi, read_only=True, data_only=True)
    except FileNotFoundError:
        raise SystemExit(f"HATA: '{girdi_dosyasi}' bulunamadi.")

    out_wb = Workbook(write_only=True)

    toplam_girdi_satir = 0
    toplam_cikti_satir = 0
    bolunen_satir = 0
    ilerleme_araligi = 25_000

    for sayfa_adi in wb.sheetnames:
        ws = wb[sayfa_adi]
        rows = ws.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            print(f"  '{sayfa_adi}': bos sayfa, atlandi.", flush=True)
            continue

        if "yr" not in headers:
            print(f"  '{sayfa_adi}': 'yr' sutunu yok, OLDUGU GIBI kopyalaniyor "
                  f"(istatistik sayfasi olabilir).", flush=True)
            out_ws = out_wb.create_sheet(sayfa_adi)
            out_ws.append(headers)
            for r in rows:
                out_ws.append(list(r) if r else [])
            continue

        idx_yr = headers.index("yr")
        idx_cumle_no = headers.index("Cümle No") if "Cümle No" in headers else None

        out_ws = out_wb.create_sheet(sayfa_adi)
        out_ws.append(headers)

        sayfa_satir = 0
        for r in rows:
            if r is None or all(v is None for v in r):
                continue
            sayfa_satir += 1
            toplam_girdi_satir += 1
            if sayfa_satir % ilerleme_araligi == 0:
                print(f"  '{sayfa_adi}': {sayfa_satir:,} satir islendi", flush=True)

            r = list(r)
            metin = r[idx_yr] if idx_yr < len(r) else None
            parcalar = nokta_ile_cumlelere_ayir(metin)

            if len(parcalar) <= 1:
                # Degisiklik yok - satir oldugu gibi yaziliyor.
                out_ws.append(r)
                toplam_cikti_satir += 1
                continue

            bolunen_satir += 1
            for alt_i, parca in enumerate(parcalar):
                yeni_satir = list(r)
                yeni_satir[idx_yr] = parca
                if idx_cumle_no is not None:
                    yeni_satir[idx_cumle_no] = cumle_no_alt_numara(
                        r[idx_cumle_no] if idx_cumle_no < len(r) else None,
                        alt_i,
                    )
                out_ws.append(yeni_satir)
                toplam_cikti_satir += 1

        print(f"  '{sayfa_adi}' bitti: {sayfa_satir:,} girdi satiri.", flush=True)

    wb.close()

    print("Cikti dosyasi yaziliyor...", flush=True)
    out_wb.save(cikti_dosyasi)

    print()
    print("=" * 60)
    print(f"Toplam girdi satiri      : {toplam_girdi_satir:,}")
    print(f"Birden fazla cumle bulunup bolunen satir: {bolunen_satir:,} "
          f"(%{100*bolunen_satir/toplam_girdi_satir:.2f})")
    print(f"Toplam cikti satiri      : {toplam_cikti_satir:,}")
    print(f"Cikti: {cikti_dosyasi}")
    print("Bitti.")


if __name__ == "__main__":
    main()
