# -*- coding: utf-8 -*-
"""
Kemer / Hanya - pandemi dönemine göre kelime kullanım sıklığı analizi.

KULLANIM: Aşağıdaki "AYARLAR" bölümünü değiştirip dosyayı yeniden çalıştır.
Değiştirmen gereken SADECE iki şey:
  1) BOYUT       -> hangi boyutun metin sütununu kullanacağız
  2) KELIME_GRUPLARI -> saymak istediğin kelime(ler)/kelime grupları ve
                         her birinin TÜM çekim varyantları (sen yazıyorsun,
                         kök bulma/lemmatizasyon yok - tam kontrol sende)

Negasyon kuralı: bir kelime varyantı eşleşse bile, bulunduğu "|" ile ayrılmış
segment içinde "değil", "değildi", "değilmiş", "yok", "hiç", "asla" gibi bir
olumsuzluk ifadesi geçiyorsa o eşleşme SAYILMAZ (ne pozitif ne ayrı bir
sayaçta - tamamen dışarıda bırakılır).

Çıktı: hem ham sayı hem de normalize edilmiş oran (binde - segment başına)
tablosu (CSV + ekrana yazdırma) ve Kemer/Hanya karşılaştırmalı zaman serisi
grafiği (küçük-çoklu, h4_grafik.py ile aynı görsel dil).
"""
import re
import pandas as pd
import matplotlib.pyplot as plt

# Script'i Excel dosyanla AYNI klasöre koy ve dosya adını burada güncelle.
EXCEL_PATH = "maqudamin.xlsx"
OUT_DIR = "."

# ======================= AYARLAR (BURAYI DEĞİŞTİR) =======================

BOYUT = "temizlik"   # kullanılabilir: Personel, ücret, temizlik, odakonforu, rekreasyon, yiyecek içecek

KELIME_GRUPLARI = {
    "temiz": [
        "temiz", "temizdi", "temizdir", "temizmiş", "temizmişti",
        "temizlendi", "temizleniyor", "temizleniyordu", "temizlenir",
        "temizlenmiş", "temizlenmişti", "tertemiz", "tertemizdi",
        "pırıl pırıl",
    ],
    "kirli": [
        "kirli", "kirliydi", "kirlidir", "kirlenmiş", "kirlenmişti",
        "kirleniyor", "kirleniyordu", "kir",
    ],
    "küflü": [
        "küflü", "küflüydü", "küflenmiş", "küflenmişti", "küf",
    ],
    "pis": [
        "pis", "pisti", "pisdi", "pismiş", "pistir",
        "pislik", "pislikti", "pislikler",
    ],
    "berbat": [
        "berbat", "berbattı", "berbatdı", "berbatmış", "berbattır",
    ],
    "pis koku": [
        "pis koku", "pis kokuyordu", "pis kokuyor", "pis kokular",
        "pis kokulu", "pis kokusu", "pis kokan", "pis kokuyu",
        "pis bir koku",
    ],
}

# ===========================================================================

NEGATION_MARKERS = ["değil", "değildi", "değilmiş", "yok", "hiç", "asla"]


def normalize_donem(x):
    if pd.isna(x):
        return None
    s = str(x).strip().lower()
    s = (s.replace("ö", "o").replace("ı", "i").replace("ş", "s")
           .replace("ç", "c").replace("ğ", "g").replace("ü", "u"))
    if "onces" in s:
        return "Pandemi Öncesi"
    if "donem" in s:
        return "Pandemi Dönemi"
    if "sonras" in s:
        return "Pandemi Sonrası"
    return None


DONEM_SIRA = ["Pandemi Öncesi", "Pandemi Dönemi", "Pandemi Sonrası"]


def segment_has_negation(segment_lower):
    return any(neg in segment_lower for neg in NEGATION_MARKERS)


def count_matches_in_segment(segment, variant_patterns):
    """Bir segment içinde, her varyant için ayrı ayrı (çakışmayan) eşleşme sayısı döndürür."""
    seg_lower = segment.lower()
    negated = segment_has_negation(seg_lower)
    total = 0
    for pat in variant_patterns:
        found = len(pat.findall(segment))
        if found and not negated:
            total += found
    return total


def build_patterns(variants):
    pats = {}
    for v in variants:
        # kelime sınırı - Türkçe karakterleri de kapsayacak şekilde \b yerine
        # negatif lookaround kullanıyoruz (küçük/büyük harf duyarsız)
        esc = re.escape(v)
        pat = re.compile(r"(?<![a-zçğıöşü])" + esc + r"(?![a-zçğıöşü])", re.IGNORECASE)
        pats[v] = pat
    return pats


def main():
    df = pd.read_excel(EXCEL_PATH)
    df["donem"] = df["yil"].apply(normalize_donem)
    df = df[df["donem"].notna()]
    df = df[df["bolge"].isin(["Kemer", "Hanya"])]

    text_col = BOYUT
    sub = df[df[text_col].notna()][["bolge", "donem", text_col]].copy()

    # grup -> {varyant: derlenmiş_regex}
    grup_patterns = {grp: build_patterns(variants) for grp, variants in KELIME_GRUPLARI.items()}

    # her (bolge, donem) icin: toplam segment sayisi (normalize taban) + her grup icin eslesme sayisi
    results = []
    grouped = sub.groupby(["bolge", "donem"])
    for (bolge, donem), g in grouped:
        all_segments = []
        for cell in g[text_col]:
            all_segments.extend([s.strip() for s in str(cell).split("|") if s.strip()])
        n_segment = len(all_segments)

        row = {"bolge": bolge, "donem": donem, "n_segment": n_segment}
        for grp, variants in grup_patterns.items():
            total = 0
            for seg in all_segments:
                total += count_matches_in_segment(seg, list(variants.values()))
            row[grp] = total
            row[f"{grp}_oran_binde"] = round((total / n_segment) * 1000, 3) if n_segment else 0.0
        results.append(row)

    res = pd.DataFrame(results)
    res["donem"] = pd.Categorical(res["donem"], categories=DONEM_SIRA, ordered=True)
    res = res.sort_values(["bolge", "donem"]).reset_index(drop=True)

    csv_path = f"{OUT_DIR}/{BOYUT}_kelime_sonuc.csv"
    res.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(res.to_string(index=False))
    print("\nCSV:", csv_path)

    # ---------------- grafik ----------------
    KEMER = "#2a78d6"
    HANYA = "#eb6834"
    TEXT_PRIMARY = "#0b0b0b"
    TEXT_SECONDARY = "#52514e"
    GRID = "#dedcd6"
    SURFACE = "#fcfcfb"

    grups = list(KELIME_GRUPLARI.keys())
    n = len(grups)
    ncols = 2 if n > 1 else 1
    nrows = (n + ncols - 1) // ncols

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(nrows, ncols, figsize=(5.3 * ncols, 3.8 * nrows + 0.6), dpi=200, facecolor=SURFACE, squeeze=False)
    axes_flat = axes.flat
    x = list(range(len(DONEM_SIRA)))
    xlabels = [d.replace(" ", "\n") for d in DONEM_SIRA]

    for idx, grp in enumerate(grups):
        ax = axes_flat[idx]
        ax.set_facecolor(SURFACE)
        for spine in ["top", "right", "left"]:
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.spines["bottom"].set_linewidth(1)
        ax.grid(axis="y", color=GRID, linewidth=1, zorder=0)
        ax.set_axisbelow(True)

        for dest, color, marker in [("Kemer", KEMER, "o"), ("Hanya", HANYA, "s")]:
            dsub = res[res["bolge"] == dest].set_index("donem").reindex(DONEM_SIRA)
            vals = dsub[f"{grp}_oran_binde"].tolist()
            ax.plot(x, vals, color=color, linewidth=2, marker=marker, markersize=8,
                     markerfacecolor=color, markeredgecolor=SURFACE, markeredgewidth=1.5,
                     zorder=3, solid_capstyle="round", solid_joinstyle="round")
            for xi, yi in zip(x, vals):
                if pd.notna(yi):
                    ax.annotate(f"{yi:.2f}", (xi, yi), textcoords="offset points",
                                xytext=(0, 9), ha="center", va="bottom", fontsize=8,
                                color=TEXT_SECONDARY)

        ax.set_xticks(x)
        ax.set_xticklabels(xlabels, fontsize=9, color=TEXT_PRIMARY)
        ax.tick_params(axis="y", labelsize=8, colors=TEXT_SECONDARY, length=0)
        ax.set_title(f'"{grp}"', fontsize=12, color=TEXT_PRIMARY, fontweight="bold", pad=10, loc="left")
        ymin, ymax = ax.get_ylim()
        pad = (ymax - ymin) * 0.2 if ymax > ymin else 1
        ax.set_ylim(0, ymax + pad)

    for j in range(len(grups), nrows * ncols):
        axes_flat[j].axis("off")

    handles = [
        plt.Line2D([0], [0], color=KEMER, linewidth=2, marker="o", markersize=8,
                   markerfacecolor=KEMER, markeredgecolor=SURFACE, label="Kemer"),
        plt.Line2D([0], [0], color=HANYA, linewidth=2, marker="s", markersize=8,
                   markerfacecolor=HANYA, markeredgecolor=SURFACE, label="Hanya"),
    ]
    fig.suptitle(f"Şekil: {BOYUT.capitalize()} Boyutunda Pandemi Dönemine Göre Kelime Kullanım Sıklığı (‰, segment başına)",
                 fontsize=11.5, color=TEXT_PRIMARY, y=0.985, fontweight="bold")
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.925), fontsize=11, labelcolor=TEXT_PRIMARY)
    fig.subplots_adjust(hspace=0.55, wspace=0.3, top=0.80, bottom=0.08, left=0.08, right=0.96)

    png_path = f"{OUT_DIR}/{BOYUT}_kelime_grafik.png"
    fig.savefig(png_path, facecolor=SURFACE, bbox_inches="tight")
    print("PNG:", png_path)


if __name__ == "__main__":
    main()
