# -*- coding: utf-8 -*-
"""
Generator dedykowanych ilustracji slajdowych (300 DPI) dla części Dawida:
1. FIG_Slajd3_Pipeline_Danych.png       -> Slajd 3 (redukcja 57.6 GB/h -> ~14-28 MB/dzień + Syslogic RML A4NX)
2. FIG_Slajd5_S01_S10_i_L1L3.png       -> Slajd 5 lewa strona (wykonalność S01-S10 + granice L1-L3)
3. FIG_Slajd8_Uniwersalnosc_Syslogic.png -> Slajd 8 / Q&A (85% rdzeń Syslogic + 15% Vehicle Kit: EZT/Tramwaj/Metro)
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Spójna paleta zespołu
DARK = "#0F172A"
SLATE = "#334155"
MUTED = "#64748B"
BORDER = "#CBD5E1"
BG_LIGHT = "#F8FAFC"

BLUE = "#1D4ED8"
BLUE_BG = "#EFF6FF"
BLUE_BD = "#93C5FD"

GREEN = "#15803D"
GREEN_BG = "#F0FDF4"
GREEN_BD = "#86EFAC"

AMBER = "#B45309"
AMBER_BG = "#FFFBEB"
AMBER_BD = "#FCD34D"

RED = "#B91C1C"
RED_BG = "#FEF2F2"
RED_BD = "#FCA5A5"

PURPLE = "#6D28D9"
PURPLE_BG = "#F5F3FF"
PURPLE_BD = "#C4B5FD"


def draw_box(ax, x, y, w, h, fc, ec, lw=1.6, r=0.015, z=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z,
    )
    ax.add_patch(patch)
    return patch


def draw_arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.8, z=3):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.5",
        color=color, linewidth=lw, zorder=z,
    )
    ax.add_patch(arr)


# ==============================================================================
# 1. SLAJD 3: PIPELINE DANYCH & ARCHITEKTURA DWUPROCESOWA SYSLOGIC RML A4NX
# ==============================================================================
def render_slide3_pipeline():
    fig, ax = plt.subplots(figsize=(13.5, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Nagłówek
    ax.text(0.02, 0.94, "TOR DANYCH I REDUKCJA PASMA: OD SUROWYCH PRÓBEK DO EDGE L1/L2",
            fontsize=14.5, fontweight="bold", color=DARK, va="top")
    ax.text(0.02, 0.885, "4 czujniki/węzeł (2× Tekbox TBCP2 + 2× pasywna sonda pola H) + pasywny TCMS-RO  |  Redukcja >2000× na Syslogic RML A4NX",
            fontsize=9.8, color=SLATE, va="top")

    # Pasek podsumowania budżetu danych (góra prawa)
    draw_box(ax, 0.72, 0.855, 0.26, 0.105, BLUE_BG, BLUE_BD, lw=1.5, r=0.012)
    ax.text(0.85, 0.925, "BUDŻET DANYCH (1 WĘZEŁ)", fontsize=8.5, fontweight="bold", color=BLUE, ha="center", va="center")
    ax.text(0.85, 0.885, "57,6 GB/h  →  ~14 MB/dzień", fontsize=11.0, fontweight="bold", color=DARK, ha="center", va="center")

    # 4 etapy poziome (x: 0.02..0.22, 0.26..0.46, 0.50..0.73, 0.77..0.98)
    y_top = 0.25
    h_box = 0.54

    # ETAP 1: Czujniki + ADC
    draw_box(ax, 0.02, y_top, 0.20, h_box, BG_LIGHT, BORDER, lw=1.6)
    draw_box(ax, 0.02, y_top + h_box - 0.085, 0.20, 0.085, DARK, DARK, lw=1.0, r=0.01)
    ax.text(0.12, y_top + h_box - 0.042, "1. AKWIZYCJA (W1 / W2)", fontsize=9.5, fontweight="bold", color="white", ha="center", va="center")

    ax.text(0.035, 0.66, "CH1–CH2: 2× Tekbox TBCP2", fontsize=8.8, fontweight="bold", color=BLUE)
    ax.text(0.035, 0.62, "• Prąd CM wiązki TC1 i bonding\n• Izolacja galwaniczna, PEEK", fontsize=8.0, color=SLATE, va="top")

    ax.text(0.035, 0.52, "CH3–CH4: 2× Pasywna sonda H", fontsize=8.8, fontweight="bold", color=PURPLE)
    ax.text(0.035, 0.48, "• CH3: pole bliskie (d = 50 mm)\n• CH4: tło obce APS (≥ 2,5 m)", fontsize=8.0, color=SLATE, va="top")

    ax.text(0.035, 0.38, "TCMS-RO (odcięte TX)", fontsize=8.8, fontweight="bold", color=GREEN)
    ax.text(0.035, 0.34, "• Tryb, prąd, V_cat, v, temp.", fontsize=8.0, color=SLATE, va="top")

    draw_box(ax, 0.035, 0.265, 0.17, 0.045, RED_BG, RED_BD, lw=1.1, r=0.008)
    ax.text(0.12, 0.287, "4 × 2 MS/s × 16 bit = 57,6 GB/h", fontsize=7.9, fontweight="bold", color=RED, ha="center", va="center")

    draw_arrow(ax, 0.225, 0.52, 0.255, 0.52, color=BLUE, lw=2.2)

    # ETAP 2: FPGA / AFE
    draw_box(ax, 0.26, y_top, 0.20, h_box, BG_LIGHT, BORDER, lw=1.6)
    draw_box(ax, 0.26, y_top + h_box - 0.085, 0.20, 0.085, BLUE, BLUE, lw=1.0, r=0.01)
    ax.text(0.36, y_top + h_box - 0.042, "2. FPGA / AFE (DSP)", fontsize=9.5, fontweight="bold", color="white", ha="center", va="center")

    ax.text(0.275, 0.66, "Okno i transformata", fontsize=8.8, fontweight="bold", color=DARK)
    ax.text(0.275, 0.62, "• Okno Hanna N = 2048 próbek\n• FFT → uśrednione PSD\n• Pasma: 10–150 k / 0,15–30 / 30–100M", fontsize=7.9, color=SLATE, va="top")

    ax.text(0.275, 0.49, "Cechy wektorowe (10 Hz)", fontsize=8.8, fontweight="bold", color=DARK)
    ax.text(0.275, 0.45, "• dBµA / dBµV (RMS, szczyt, Δ)\n• Kurtoza + crest factor (impulsy)\n• Stosunek CH3/CH4 (tło obce)", fontsize=7.9, color=SLATE, va="top")

    draw_box(ax, 0.275, 0.265, 0.17, 0.045, BLUE_BG, BLUE_BD, lw=1.1, r=0.008)
    ax.text(0.36, 0.287, "PTP/PPS ±1 ms + Ring Buffer", fontsize=8.0, fontweight="bold", color=BLUE, ha="center", va="center")

    draw_arrow(ax, 0.465, 0.52, 0.495, 0.52, color=BLUE, lw=2.2)

    # ETAP 3: Syslogic RML A4NX (2 procesy)
    draw_box(ax, 0.50, y_top, 0.24, h_box, "#F8FAFF", BLUE, lw=2.0)
    draw_box(ax, 0.50, y_top + h_box - 0.085, 0.24, 0.085, DARK, DARK, lw=1.0, r=0.01)
    ax.text(0.62, y_top + h_box - 0.042, "3. SYSLOGIC RML A4NX (EDGE)", fontsize=9.5, fontweight="bold", color="white", ha="center", va="center")

    # Proces 1
    draw_box(ax, 0.515, 0.495, 0.21, 0.195, GREEN_BG, GREEN_BD, lw=1.3, r=0.01)
    ax.text(0.525, 0.665, "PROCES 1: CPU Watchdog (10 Hz)", fontsize=8.5, fontweight="bold", color=GREEN)
    ax.text(0.525, 0.630, "• Deterministyczny NumPy float32\n• Czas inferencji: ~0,2 ms / okno\n• K-means + Mahalanobis + CUSUM\n• Model .npz ~11 KB + SHA-256", fontsize=7.7, color=DARK, va="top")

    # Proces 2
    draw_box(ax, 0.515, 0.268, 0.21, 0.205, PURPLE_BG, PURPLE_BD, lw=1.3, r=0.01)
    ax.text(0.525, 0.448, "PROCES 2: GPU Worker (Async)", fontsize=8.5, fontweight="bold", color=PURPLE)
    ax.text(0.525, 0.413, "• Wyzwalany tylko przy alarmie L1\n• Zrzut z bufora: 1,6 MB / 100 ms\n• STFT + kurtoza na Jetson Orin NX\n• Zero blokowania pętli L1", fontsize=7.7, color=DARK, va="top")

    draw_arrow(ax, 0.745, 0.52, 0.775, 0.52, color=BLUE, lw=2.2)

    # ETAP 4: Wyjście + Archiwum
    draw_box(ax, 0.78, y_top, 0.20, h_box, BG_LIGHT, BORDER, lw=1.6)
    draw_box(ax, 0.78, y_top + h_box - 0.085, 0.20, 0.085, GREEN, GREEN, lw=1.0, r=0.01)
    ax.text(0.88, y_top + h_box - 0.042, "4. WYJŚCIE I UTRZYMANIE", fontsize=9.5, fontweight="bold", color="white", ha="center", va="center")

    ax.text(0.795, 0.66, "4 jawne stany wyjściowe", fontsize=8.8, fontweight="bold", color=DARK)
    ax.text(0.795, 0.62, "• NORMA (baza + TCMS OK)\n• PODEJRZENIE ANOMALII (L1/L2)\n• NIEJEDNOZNACZNY (tło CH4 / poza bazą)\n• AWARIA TORU (sensor / TCMS stale)", fontsize=7.6, color=SLATE, va="top")

    ax.text(0.795, 0.45, "Archiwum i zlecenia", fontsize=8.8, fontweight="bold", color=DARK)
    ax.text(0.795, 0.41, "• Cechy: ~14 MB/dzień (EZT ~28 MB)\n• Alerty P1 / P2 (bez wycofania)\n• Eksport JSON / UI zajezdni", fontsize=7.7, color=SLATE, va="top")

    draw_box(ax, 0.795, 0.265, 0.17, 0.045, AMBER_BG, AMBER_BD, lw=1.1, r=0.008)
    ax.text(0.88, 0.287, "EN 50155 | EN 50121-3-2 | HL3", fontsize=7.9, fontweight="bold", color=AMBER, ha="center", va="center")

    # Stopka z 4 regułami
    draw_box(ax, 0.02, 0.04, 0.96, 0.16, "#F1F5F9", BORDER, lw=1.2, r=0.01)
    ax.text(0.035, 0.155, "KLUCZOWE ZASADY ARCHITEKTURY EDGE:", fontsize=8.8, fontweight="bold", color=DARK)
    ax.text(
        0.035, 0.115,
        "1. Ciągły zapis surowych 57,6 GB/h jest niemożliwy na flocie — zapisujemy tylko cechy 10 Hz (~14 MB/dzień/węzeł) + wyzwalane zrzuty 1,6 MB.\n"
        "2. Proces 1 (L1) nie używa ciężkich sieci neuronowych ani GPU — działa deterministycznie w ~0,2 ms i jest weryfikowalny przez SHA-256.\n"
        "3. Brak alarmu L1 ≠ zgodność z normą EN 50121 (pole bliskie 50 mm ≠ pomiar 10 m). Alerty planują inspekcję P1/P2, nigdy nie wycofują pojazdu.",
        fontsize=8.2, color=SLATE, va="top", linespacing=1.45
    )

    out_path = os.path.join(OUT_DIR, "FIG_Slajd3_Pipeline_Danych.png")
    plt.tight_layout(pad=0.4)
    plt.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"Zapisano: {out_path}")


# ==============================================================================
# 2. SLAJD 5 (LEWA STRONA): MACIERZ S01-S10 + GRANICE L1-L3
# ==============================================================================
def render_slide5_matrix():
    fig, ax = plt.subplots(figsize=(8.6, 6.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.02, 0.965, "WYKAZ WYKONALNOŚCI SCENARIUSZY S01–S10 I GRANICE L1–L3",
            fontsize=12.5, fontweight="bold", color=DARK, va="top")
    ax.text(0.02, 0.922, "Uczciwa ocena bez „magii AI”: co rozstrzyga pojedynczy czujnik, co para CH1–CH4 + TCMS, a czego system NIE robi",
            fontsize=8.6, color=SLATE, va="top")

    # Nagłówek tabeli
    y_hdr = 0.855
    draw_box(ax, 0.02, y_hdr, 0.96, 0.048, DARK, DARK, lw=1.0, r=0.008)
    ax.text(0.035, y_hdr + 0.024, "ID", fontsize=8.3, fontweight="bold", color="white", va="center")
    ax.text(0.10, y_hdr + 0.024, "Scenariusz (skrót)", fontsize=8.3, fontweight="bold", color="white", va="center")
    ax.text(0.45, y_hdr + 0.024, "Mechanizm rozstrzygający", fontsize=8.3, fontweight="bold", color="white", va="center")
    ax.text(0.84, y_hdr + 0.024, "Status / Poziom", fontsize=8.3, fontweight="bold", color="white", va="center")

    rows = [
        ("S01", "Skok emisji po naprawie falownika", "CUSUM + 2-oknowa histereza, kontrola TCMS", "TAK (L1)", GREEN, GREEN_BG, GREEN_BD),
        ("S02", "Powolna degradacja filtra / połączeń", "Dryft EWMA vs baza referencyjna + Δ CH1–CH3", "TAK (L1→L2)", GREEN, GREEN_BG, GREEN_BD),
        ("S03", "Degradacja ekranu / korozja (Δ CH1)", "Wzrost prądu CM na TBCP2 przy stałym TCMS", "TAK (L1+L2)", GREEN, GREEN_BG, GREEN_BD),
        ("S04", "Nowy odbiornik / zmiana softu TCMS", "Wersjonowanie bazy + status „poza pokryciem”", "WARUNKOWO", AMBER, AMBER_BG, AMBER_BD),
        ("S05", "Tło obce (sąsiedni pociąg / sieć)", "Korelacja CH4 (APS) + odrzucenie wspólnego tła", "TAK (Ochrona FA)", GREEN, GREEN_BG, GREEN_BD),
        ("S06", "Zmiana warunków trasy / tunel", "Kontekst TCMS + profil Tunel/Otwarty Szlak", "WARUNKOWO", AMBER, AMBER_BG, AMBER_BD),
        ("S07", "Awaria toru / odklejenie / TCMS stale", "Watchdog σ_CH3, SNR, korelacja z I_TCMS", "TAK (Self-Test)", GREEN, GREEN_BG, GREEN_BD),
        ("S08", "Rozróżnienie źródło vs sprzężenie", "Relacja CH1/CH2 (prąd) vs CH3 (pole) + STFT", "HIPOTEZA L2", BLUE, BLUE_BG, BLUE_BD),
        ("S09", "Przewidywanie zgodności z EN 50121", "Pole bliskie 50 mm ≠ pomiar 10 m (kontrprzykład)", "NIE (ZABRONIONE)", RED, RED_BG, RED_BD),
        ("S10", "Usterka przerywana (łuk / styk)", "Ring buffer 1,6 MB + kurtoza + STFT (Proces 2)", "TAK (L2 Async)", GREEN, GREEN_BG, GREEN_BD),
    ]

    row_h = 0.056
    y_cur = y_hdr - 0.008 - row_h
    for idx, (sid, desc, mech, st, st_c, bg_c, bd_c) in enumerate(rows):
        row_bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
        draw_box(ax, 0.02, y_cur, 0.96, row_h - 0.004, row_bg, BORDER, lw=0.7, r=0.006)
        yc = y_cur + (row_h - 0.004) / 2
        ax.text(0.035, yc, sid, fontsize=8.3, fontweight="bold", color=DARK, va="center")
        ax.text(0.10, yc, desc, fontsize=8.0, color=DARK, va="center")
        ax.text(0.45, yc, mech, fontsize=7.6, color=SLATE, va="center")

        draw_box(ax, 0.815, y_cur + 0.007, 0.155, row_h - 0.018, bg_c, bd_c, lw=1.0, r=0.006)
        ax.text(0.8925, yc, st, fontsize=7.4, fontweight="bold", color=st_c, ha="center", va="center")
        y_cur -= row_h

    # Dolne 3 karty L1 / L2 / L3
    y_cards = 0.035
    h_cards = 0.185
    cards = [
        (0.02, "L1: DETEKCJA (TAK)", GREEN, GREEN_BG, GREEN_BD,
         "• Szybki watchdog 0,2 ms (10 Hz)\n• Skok (CUSUM) i dryft (EWMA)\n• Jawny status NIEJEDNOZNACZNY\n  gdy poza bazą lub tło CH4"),
        (0.35, "L2: HIPOTEZA (OSTROŻNIE)", BLUE, BLUE_BG, BLUE_BD,
         "• Relacja ΔCH1/CH2 vs ΔCH3\n• STFT + kurtoza (łuk vs filtr)\n• Zawęża inspekcję P1/P2,\n  nie zastępuje diagnosty"),
        (0.68, "L3: RYZYKO (GRANICE)", RED, RED_BG, RED_BD,
         "• Tylko pasmo trendu z kalibracją\n• ZAKAZ predykcji wyniku OATS 10 m\n• ZAKAZ twardego wycofania\n  pojazdu z ruchu przez algorytm"),
    ]
    for cx, title, col, bg, bd, body in cards:
        draw_box(ax, cx, y_cards, 0.30, h_cards, bg, bd, lw=1.4, r=0.01)
        ax.text(cx + 0.015, y_cards + h_cards - 0.028, title, fontsize=8.4, fontweight="bold", color=col, va="center")
        ax.text(cx + 0.015, y_cards + h_cards - 0.058, body, fontsize=7.5, color=DARK, va="top", linespacing=1.35)

    out_path = os.path.join(OUT_DIR, "FIG_Slajd5_S01_S10_i_L1L3.png")
    plt.tight_layout(pad=0.35)
    plt.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"Zapisano: {out_path}")


# ==============================================================================
# 3. SLAJD 8 / Q&A: UNIWERSALNOŚĆ NA 3 SEGMENTY TABORU (85% RDZEŃ + 15% KIT)
# ==============================================================================
def render_slide8_universal():
    fig, ax = plt.subplots(figsize=(13.5, 6.0), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.02, 0.95, "UNIWERSALNOŚĆ PLATFORMY: 85% WSPÓLNY RDZEŃ + 15% VEHICLE KIT",
            fontsize=14.5, fontweight="bold", color=DARK, va="top")
    ax.text(0.02, 0.895, "Jeden kod L1/L2 i jeden komputer Syslogic RML A4NX (16,8–137,5 V DC) obsługuje EZT, Tramwaj i Metro przez wymianę profilu .npz",
            fontsize=9.8, color=SLATE, va="top")

    # Góra: Wspólny Rdzeń 85%
    draw_box(ax, 0.02, 0.60, 0.96, 0.25, BLUE_BG, BLUE, lw=2.0, r=0.015)
    ax.text(0.04, 0.815, "85% WSPÓLNY RDZEŃ COTS & SOFT (BEZ ZMIAN KODU MIĘDZY POJAZDAMI)",
            fontsize=10.5, fontweight="bold", color=BLUE, va="center")

    core_items = [
        (0.04, "Hardware Edge", "Syslogic RML A4NX (Jetson Orin NX)\nZasilanie 16,8–137,5 V DC (24/36/110 V)\nEN 50155, EN 50121-3-2, EN 45545-2 HL3"),
        (0.36, "Czujniki i Akwizycja", "2× Tekbox TBCP2 (CH1–CH2, fi 32 mm)\n2× pasywna sonda pola H (CH3–CH4)\nPasywny TCMS-RO (odcięte TX)"),
        (0.68, "Runtime L1 + L2", "Proces 1: NumPy float32 (~0,2 ms / okno)\nProces 2: STFT GPU na zrzutach 1,6 MB\nWersjonowany plik .npz (~11 KB) + SHA-256"),
    ]
    for ix, ititle, ibody in core_items:
        draw_box(ax, ix, 0.625, 0.28, 0.155, "white", BLUE_BD, lw=1.2, r=0.01)
        ax.text(ix + 0.015, 0.752, ititle, fontsize=9.0, fontweight="bold", color=DARK, va="center")
        ax.text(ix + 0.015, 0.720, ibody, fontsize=8.0, color=SLATE, va="top", linespacing=1.35)

    # Strzałki w dół do 3 pojazdów
    for x_mid in (0.175, 0.50, 0.825):
        draw_arrow(ax, x_mid, 0.60, x_mid, 0.535, color=BLUE, lw=2.2)

    # 3 Karty pojazdów (15% Vehicle Kit)
    vehicles = [
        (0.02, "1. POCIĄG EZT (ezt_3czl)", GREEN, GREEN_BG, GREEN_BD,
         "• Węzły: 2× (TC1 + TC2, pod pudłem)\n"
         "• Zasilanie: 110 V DC, GPS/PTP OK\n"
         "• Profil .npz: ezt_3czl_model.npz (8,7 KB)\n"
         "• Baza: otwarty szlak, niskie tło obce\n"
         "• Rola: OPTYMALNY DO PILOTAŻU #1"),
        (0.345, "2. TRAMWAJ 100% LF (tramwaj)", AMBER, AMBER_BG, AMBER_BD,
         "• Węzły: 1–2× NA DACHU (podłoga 320 mm)\n"
         "• Zasilanie: 24 V DC + osłona UV/+80°C\n"
         "• Profil .npz: tramwaj_model.npz (10,2 KB)\n"
         "• Baza: ostra filtracja tła CH4 (S05)\n"
         "• Rola: wysokie tło miejskie i łuki"),
        (0.67, "3. METRO (metro)", PURPLE, PURPLE_BG, PURPLE_BD,
         "• Węzły: 2–4× pod pudłem (skrajnia 3. szyna)\n"
         "• Zasilanie: 110 V DC, lokalne PTP (brak GPS)\n"
         "• Profil .npz: metro_model.npz (11,0 KB)\n"
         "• Baza: profil Tunel / Otwarty (S06) + priorytet CH1/CH2\n"
         "• Rola: odbicia pola H we wnęce tunelowej"),
    ]
    for vx, vtitle, vcol, vbg, vbd, vbody in vehicles:
        draw_box(ax, vx, 0.14, 0.31, 0.39, vbg, vbd, lw=1.8, r=0.012)
        draw_box(ax, vx, 0.465, 0.31, 0.065, vcol, vcol, lw=1.0, r=0.01)
        ax.text(vx + 0.155, 0.497, vtitle, fontsize=9.3, fontweight="bold", color="white", ha="center", va="center")
        ax.text(vx + 0.018, 0.44, vbody, fontsize=8.1, color=DARK, va="top", linespacing=1.55)

    # Stopka z potwierdzeniem testu
    draw_box(ax, 0.02, 0.03, 0.96, 0.08, "#F1F5F9", BORDER, lw=1.2, r=0.01)
    ax.text(
        0.50, 0.07,
        "DANE SYNTETYCZNE (test wielopojazdowy): Eksport .npz zweryfikowany numerycznie (max_diff = 0,000003 dB względem scikit-learn, weryfikacja SHA-256 = OK).",
        fontsize=8.5, fontweight="bold", color=DARK, ha="center", va="center",
    )

    out_path = os.path.join(OUT_DIR, "FIG_Slajd8_Uniwersalnosc_Syslogic.png")
    plt.tight_layout(pad=0.35)
    plt.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"Zapisano: {out_path}")


if __name__ == "__main__":
    render_slide3_pipeline()
    render_slide5_matrix()
    render_slide8_universal()
