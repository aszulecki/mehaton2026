"""Schemat blokowy algorytmu L1 na EMC-Edge (lewa kolumna Slajdu 4, ~35% szerokości).

Generuje pionowy diagram przepływu decyzji (PNG 300 DPI + SVG wektorowy) w palecie
spójnej z FIG1 / MOCKUP. Schemat koncepcyjny — nie zawiera wyników liczbowych.
"""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_W, FIG_H = 6.0, 9.2  # cale (układ pionowy pod ~35% szerokości slajdu)

# Kolumny układu [cale]
MX0, MX1 = 0.25, 3.85          # kolumna główna
SX0, SX1 = 4.28, 5.85          # kolumna wyjść bocznych
MCX = (MX0 + MX1) / 2.0
SCX = (SX0 + SX1) / 2.0

ARROW_COLOR = "#334155"


def draw_box(ax, x0, y0, x1, y1, title, body, face, edge,
             tsize=8.6, bsize=7.6, tcolor="#0F172A", bcolor="#334155", lw=1.5):
    patch = FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=0.07",
        facecolor=face, edgecolor=edge, linewidth=lw, zorder=2,
    )
    ax.add_patch(patch)
    cx = (x0 + x1) / 2.0
    top = y1 - 0.09
    ax.text(cx, top, title, ha="center", va="top", fontsize=tsize,
            fontweight="bold", color=tcolor, linespacing=1.22, zorder=3)
    if body:
        n_title_lines = title.count("\n") + 1
        offset = (tsize / 72.0) * (1.25 * n_title_lines + 0.35)
        ax.text(cx, top - offset, body, ha="center", va="top",
                fontsize=bsize, color=bcolor, linespacing=1.35, zorder=3)


def arrow(ax, p0, p1, label=None, label_pos="right", lw=1.4, ls="-"):
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-|>", mutation_scale=12, linewidth=lw,
        color=ARROW_COLOR, linestyle=ls, zorder=1,
    ))
    if label:
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        if label_pos == "right":
            ax.text(mx + 0.07, my, label, ha="left", va="center", fontsize=6.8,
                    fontweight="bold", color="#475569")
        else:  # nad strzałką poziomą
            ax.text(mx, my + 0.05, label, ha="center", va="bottom", fontsize=6.1,
                    fontweight="bold", color="#475569")


def main() -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, FIG_W)
    ax.set_ylim(0, FIG_H)
    ax.set_aspect("equal")
    ax.axis("off")

    # Nagłówek
    ax.text(FIG_W / 2, 9.02, "Algorytm L1 — przepływ decyzji na EMC-Edge",
            ha="center", va="top", fontsize=12, fontweight="bold", color="#0F172A")
    ax.text(FIG_W / 2, 8.74, "Proces 1 (CPU, ~0,2 ms / okno)  •  węzły W1/W2 → Szafa NN",
            ha="center", va="top", fontsize=8.2, color="#475569")

    # 1. Wejście: cechy z węzła + kontekst TCMS
    draw_box(ax, MX0, 7.55, MX1, 8.42,
             "1. Cechy z węzła W1/W2 (FPGA/SoC)",
             "CH1–CH2 (Tekbox TBCP2) + CH3–CH4 (pasywne sondy pola H)\n"
             "4×2 MS/s → Hanna N=2048 → PSD 10–800 kHz (10 Hz)",
             face="#EFF6FF", edge="#1D4ED8")
    draw_box(ax, SX0, 7.55, SX1, 8.42,
             "TCMS-RO",
             "tylko odczyt: prędkość,\nmoc, PWM, HVAC, wersja SW",
             face="#F0FDFA", edge="#0D9488", tsize=8.0, bsize=6.8)
    arrow(ax, (SX0, 7.985), (MX1, 7.985), "kontekst", label_pos="above")

    # Bramki 2–4 (z wyjściami bocznymi)
    gates = [
        (6.62, 7.24, "2. Bramka procesowa (S09)",
         "Wersja SW w TCMS różna od wersji bazy?",
         "WYNIK NIEJEDNOZNACZNY", "nowa wersja SW →\nwersjonowanie bazy",
         "#FEF9C3", "#EAB308"),
        (5.68, 6.30, "3. Bramka jakości danych (S07)",
         "Nasycenie ADC, zanik sygnału lub brak korelacji z TCMS?",
         "AWARIA MONITORINGU", "dane niewiarygodne →\nserwis czujnika",
         "#F1F5F9", "#64748B"),
        (4.74, 5.36, "4. Bramka otoczenia (S05 / S06)",
         "Dominacja CH4 lub wspólny skok W1+W2 (PTP 100 ms)?",
         "WYNIK NIEJEDNOZNACZNY", "obce źródło / tunel →\nflaga niepewności",
         "#FEF9C3", "#EAB308"),
    ]
    prev_bottom = 7.55
    for y0, y1, title, body, s_title, s_body, s_face, s_edge in gates:
        draw_box(ax, MX0, y0, MX1, y1, title, body,
                 face="#FEFCE8", edge="#CA8A04", bsize=7.4)
        draw_box(ax, SX0, y0, SX1, y1, s_title, s_body,
                 face=s_face, edge=s_edge, tsize=7.0, bsize=6.7)
        arrow(ax, (MCX, prev_bottom), (MCX, y1), "NIE" if prev_bottom != 7.55 else None)
        arrow(ax, (MX1, (y0 + y1) / 2), (SX0, (y0 + y1) / 2), "TAK", label_pos="above")
        prev_bottom = y0

    ax.text(SCX, 4.52,
            "W stanach bramek CUSUM\njest zamrożony — system nie\nuczy się na złych danych",
            ha="center", va="top", fontsize=6.5, style="italic", color="#64748B")

    # 5. Zamrożona baza
    draw_box(ax, MX0, 3.56, MX1, 4.42,
             "5. Zamrożona baza zdrowego pojazdu",
             "oczekiwane widmo dla bieżącego stanu TCMS:\n"
             "MLP (TCMS → EMC) lub biny TCMS + Mahalanobis\n"
             "→ rezydua w dB (pomiar − oczekiwanie)",
             face="#DBEAFE", edge="#1D4ED8", bsize=7.3)
    arrow(ax, (MCX, 4.74), (MCX, 4.42), "NIE")

    # 6. Dwutorowa detekcja
    draw_box(ax, MX0, 2.48, MX1, 3.26,
             "6. Dwutorowa detekcja L1",
             "Skok: odchylenie > τ (2 kolejne okna)\n"
             "Trend: zamrożony CUSUM > h (powolne zużycie S08)",
             face="#F8FAFC", edge="#0F172A", bsize=7.3)
    arrow(ax, (MCX, 3.56), (MCX, 3.26))

    # Wyjścia L1
    GX1 = 1.90
    RX0 = 2.20
    draw_box(ax, MX0, 1.28, GX1, 2.16,
             "BRAK WYKRYTEJ\nANOMALII", "status OK\n(≠ zgodność z EN 50121)",
             face="#DCFCE7", edge="#16A34A", tsize=7.4, bsize=6.6, tcolor="#14532D")
    draw_box(ax, RX0, 1.28, MX1, 2.16,
             "PODEJRZENIE\nANOMALII", "strefa, pasmo, trend\n→ zrzut 1,6 MB z RAM",
             face="#FEE2E2", edge="#DC2626", tsize=7.4, bsize=6.6, tcolor="#7F1D1D")
    gcx, rcx = (MX0 + GX1) / 2, (RX0 + MX1) / 2
    arrow(ax, (gcx, 2.48), (gcx, 2.16), "NIE")
    arrow(ax, (rcx, 2.48), (rcx, 2.16), "TAK")

    # Proces 2 (Jetson GPU) — L2
    draw_box(ax, SX0, 1.28, SX1, 2.16,
             "Proces 2 (Jetson GPU)",
             "STFT + kurtoza na zrzucie\n→ hipoteza L2: łuk /\nfiltr CM / bonding",
             face="#FFF7ED", edge="#EA580C", tsize=7.0, bsize=6.5)
    arrow(ax, (MX1, 1.72), (SX0, 1.72), "zrzut", label_pos="above")

    # 7. Raport dla utrzymania
    draw_box(ax, MX0, 0.30, SX1, 0.98,
             "7. Raport dla utrzymania (4 statusy) → planowa inspekcja P1/P2",
             "Alarm nie wycofuje pojazdu z ruchu  •  Brak anomalii ≠ zgodność z EN 50121\n"
             "(pole bliskie ≠ pole dalekie 10 m)",
             face="#EFF6FF", edge="#3B82F6", tsize=8.2, bsize=7.0, tcolor="#1E3A8A")
    for x in (gcx, rcx, SCX):
        arrow(ax, (x, 1.28), (x, 0.98))

    ax.text(FIG_W / 2, 0.16,
            "Schemat koncepcyjny — progi τ i h kalibrowane wyłącznie na danych zdrowego pojazdu",
            ha="center", va="center", fontsize=6.3, style="italic", color="#64748B")

    png_path = os.path.join(OUT_DIR, "FIG0_Slajd4_Schemat_L1.png")
    svg_path = os.path.join(OUT_DIR, "FIG0_Slajd4_Schemat_L1.svg")
    fig.savefig(png_path, dpi=300, facecolor="white")
    fig.savefig(svg_path, facecolor="white")
    plt.close(fig)
    print(f"Zapisano: {png_path}")
    print(f"Zapisano: {svg_path}")


if __name__ == "__main__":
    main()
