"""Generuje komunikat utrzymaniowy JSON oraz pionową makietę UI (PNG) na Slajd 7.

DANE SYNTETYCZNE — makieta ilustracyjna formatu informacji utrzymaniowej
zoptymalizowana pod lewą połowę (~48%) Slajdu 7.
"""

from __future__ import annotations

import json
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


REPORT_DATA = {
    "vehicle_id": "EZT-3CZL-014",
    "node_id": "W1 (Człon A — przekształtnik TC1)",
    "timestamp_utc": "2026-12-12T08:42:15Z",
    "sw_config_version": {
        "tcms_sw": "v4.2.1 (RO, odcięty TX)",
        "baseline": "v1.4-FROZEN-2CH",
        "sensor_profile": "2x2CH-HFCT-CM-BONDING",
    },
    "tcms_state": {
        "bin": "BIN_2",
        "mode": "Jazda PWM-B (2.4 kHz)",
        "load_pct": 78,
        "speed_kmh": 112,
        "hvac": "ON",
    },
    "status": "PODEJRZENIE_ANOMALII",
    "available_statuses": [
        "BRAK_WYKRYTEJ_ANOMALII",
        "PODEJRZENIE_ANOMALII",
        "WYNIK_NIEJEDNOZNACZNY",
        "AWARIA_MONITORINGU",
    ],
    "anomaly_zone": {
        "zone_label": "W1 (Człon A) / CH1 (HFCT wiązka CM) + CH2 (ekran/bonding)",
        "band_khz": "150–650 kHz (Nyquist OK @ 2 MS/s)",
        "delta_db": "+8.6 dB vs baza BIN_2 (wzrost relacji CH1/CH2)",
        "mahalanobis_dm": 11.4,
        "l2_hypothesis": "Hipoteza L2: wzrost CM na CH1 przy stabilnym W2 — filtr CM / ekran TC1",
    },
    "data_quality": {
        "overall": "WIARYGODNE",
        "adc_clipping": "CH1–CH2: OK (0.0%)",
        "noise_floor": "OK",
        "tcms_corr": "OK",
        "spatial_corr": "W2 (cechy 100 ms, PTP) bez skoku (odsiano S05)",
        "event_dump_mb": 0.8,
    },
    "trend": {
        "cusum_state": "PRZEKROCZONY PRÓG OSTRZEGAWCZY",
        "duration_days": 14,
        "slope": "+0.5 dB/tydz. (baza zamrożona v1.3)",
    },
    "recommended_action": (
        "Zaplanować inspekcję filtra CM, ekranu wiązki i taśmy bondingu TC1 (W1) "
        "podczas najbliższego przeglądu P1/P2."
    ),
    "safety_disclaimer": (
        "Alarm NIE wycofuje pojazdu z ruchu i NIE dowodzi niezgodności z EN 50121 "
        "(pole bliskie ≠ pole dalekie 10 m). DANE SYNTETYCZNE."
    ),
}


def draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    facecolor: str = "#FFFFFF",
    edgecolor: str = "#CBD5E1",
    lw: float = 1.2,
    radius: float = 0.015,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        transform=ax.transAxes,
        zorder=2,
    )
    ax.add_patch(patch)


def render_mockup_png(out_path: str) -> None:
    """Pionowa karta UI (7.4 × 8.4 in) gotowa pod lewą połowę Slajdu 7."""
    fig = plt.figure(figsize=(7.4, 8.4), facecolor="#F1F5F9")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Główny kontener karty
    draw_card(ax, 0.025, 0.02, 0.95, 0.96, facecolor="#F8FAFC", edgecolor="#94A3B8", lw=1.4, radius=0.018)

    # 1. Nagłówek
    draw_card(ax, 0.025, 0.875, 0.95, 0.105, facecolor="#0F172A", edgecolor="#0F172A", lw=0, radius=0.016)
    ax.text(
        0.05,
        0.942,
        "KARTA UTRZYMANIOWA EMC  |  EZT-3CZL-014",
        color="#FFFFFF",
        fontsize=12.8,
        fontweight="bold",
        va="center",
    )
    ax.text(
        0.05,
        0.900,
        f"Węzeł: {REPORT_DATA['node_id']}\nUTC: {REPORT_DATA['timestamp_utc']}  •  Baza: v1.4-FROZEN-2CH",
        color="#CBD5E1",
        fontsize=8.6,
        va="center",
        linespacing=1.35,
    )
    draw_card(ax, 0.72, 0.893, 0.23, 0.068, facecolor="#991B1B", edgecolor="#FCA5A5", lw=1.2, radius=0.012)
    ax.text(
        0.835,
        0.927,
        "DANE SYNTETYCZNE\n(MAKIETA SLAJD 7)",
        color="#FFFFFF",
        fontsize=8.1,
        fontweight="bold",
        ha="center",
        va="center",
    )

    # 2. Pasek 4 statusów w siatce 2x2
    statuses_ui = [
        (0.05, 0.818, "○ BRAK WYKRYTEJ ANOMALII", "#FFFFFF", "#64748B", "#CBD5E1", False),
        (0.51, 0.818, "● AKTYWNY: PODEJRZENIE ANOMALII", "#FEF3C7", "#92400E", "#D97706", True),
        (0.05, 0.768, "○ WYNIK NIEJEDNOZNACZNY (S05/S06)", "#FFFFFF", "#64748B", "#CBD5E1", False),
        (0.51, 0.768, "○ AWARIA MONITORINGU (S07)", "#FFFFFF", "#64748B", "#CBD5E1", False),
    ]
    for bx, by, label, bg, fg, edge, active in statuses_ui:
        draw_card(
            ax,
            bx,
            by,
            0.44,
            0.041,
            facecolor=bg,
            edgecolor=edge,
            lw=2.2 if active else 1.0,
            radius=0.01,
        )
        ax.text(
            bx + 0.22,
            by + 0.0205,
            label,
            color=fg,
            fontsize=8.4,
            fontweight="bold" if active else "normal",
            ha="center",
            va="center",
        )

    # 3. Sekcja 1: Kontekst TCMS Read-Only
    draw_card(ax, 0.05, 0.625, 0.90, 0.128, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    ax.text(0.072, 0.730, "1. KONTEKST TCMS (READ-ONLY, ODCIĘTY TX)", fontsize=9.6, fontweight="bold", color="#0F172A")
    tcms_lines = [
        f"• Klaster / Bin:  {REPORT_DATA['tcms_state']['bin']} — {REPORT_DATA['tcms_state']['mode']}",
        f"• Parametry ruchu:  {REPORT_DATA['tcms_state']['speed_kmh']} km/h  |  {REPORT_DATA['tcms_state']['load_pct']}% mocy  |  HVAC {REPORT_DATA['tcms_state']['hvac']}",
        "• Wersja SW / Baza:  TCMS v4.2.1  |  Baza L1 v1.4-FROZEN-2CH (brak adaptacji)",
    ]
    ax.text(0.072, 0.703, "\n".join(tcms_lines), fontsize=8.8, color="#334155", va="top", linespacing=1.45)

    # 4. Sekcja 2: Obszar anomalii i hipoteza L2
    draw_card(ax, 0.05, 0.442, 0.90, 0.168, facecolor="#FFFBEB", edgecolor="#F59E0B", lw=1.6)
    ax.text(0.072, 0.587, "2. OBSZAR ANOMALII I HIPOTEZA L2", fontsize=9.6, fontweight="bold", color="#92400E")
    anom_lines = [
        f"• Strefa / Kanał:  {REPORT_DATA['anomaly_zone']['zone_label']}",
        f"• Pasmo dominujące:  {REPORT_DATA['anomaly_zone']['band_khz']}",
        "• Odchylenie L1:  +8.6 dB vs BIN_2  |  Mahalanobis D_M = 11.4 (τ_M = 7.5)",
        "• Korelacja przestrzenna:  W2 (cechy 100 ms, PTP) bez skoku (odsiano S05)",
        "• Hipoteza L2:  wzrost relacji CH1/CH2 (brak pom. we/wy) — filtr CM / ekran",
    ]
    ax.text(0.072, 0.560, "\n".join(anom_lines), fontsize=8.5, color="#451A03", va="top", linespacing=1.42)

    # 5. Sekcja 3 (lewo): Jakość danych + Sekcja 4 (prawo): Trend CUSUM
    draw_card(ax, 0.05, 0.232, 0.435, 0.195, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    ax.text(0.070, 0.404, "3. JAKOŚĆ DANYCH (SANITY)", fontsize=9.2, fontweight="bold", color="#0F172A")
    qual_lines = [
        "• Ogólnie: WIARYGODNE",
        "• Nasycenie CH1/CH2: OK (0.0%)",
        "• Szum własny: OK",
        "• Korelacja TCMS: OK",
        "• Zrzut: 0.8 MB/węzeł (100 ms)",
    ]
    ax.text(0.070, 0.376, "\n".join(qual_lines), fontsize=8.4, color="#334155", va="top", linespacing=1.48)

    draw_card(ax, 0.505, 0.232, 0.445, 0.195, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    ax.text(0.525, 0.404, "4. TREND CUSUM (14 DNI)", fontsize=9.2, fontweight="bold", color="#0F172A")
    ax.text(0.525, 0.377, "+0.5 dB/tydz. (próg h=12 przekr.)", fontsize=8.2, color="#B91C1C", fontweight="bold")

    ax_mini = fig.add_axes([0.555, 0.262, 0.375, 0.100])
    d = np.arange(0, 15)
    cusum_mini = np.array([0.5, 0.7, 1.1, 1.8, 2.7, 3.6, 4.9, 6.4, 8.1, 10.0, 12.1, 14.3, 16.5, 18.8, 21.2])
    ax_mini.plot(d, cusum_mini, color="#DC2626", lw=2.0, marker="o", markersize=3.2)
    ax_mini.axhline(12.0, color="#64748B", ls="--", lw=1.1)
    ax_mini.text(0.4, 13.3, "Próg CUSUM (h=12)", fontsize=7.4, color="#475569")
    ax_mini.set_xlim(0, 14)
    ax_mini.set_ylim(0, 24)
    ax_mini.set_xlabel("Dni", fontsize=7.5, labelpad=1)
    ax_mini.set_ylabel("CUSUM", fontsize=7.5)
    ax_mini.tick_params(labelsize=7.3)
    ax_mini.grid(True, ls=":", alpha=0.5)

    # 6. Sugerowana akcja na przeglądzie P1/P2
    draw_card(ax, 0.05, 0.125, 0.90, 0.092, facecolor="#EFF6FF", edgecolor="#3B82F6", lw=1.4)
    ax.text(0.072, 0.195, "SUGEROWANA DECYZJA UTRZYMANIOWA (P1/P2):", fontsize=9.0, fontweight="bold", color="#1E3A8A")
    ax.text(
        0.072,
        0.168,
        "Zaplanować inspekcję filtra CM, ekranu wiązki i taśmy bondingu\nTC1 (W1) podczas najbliższego planowego przeglądu P1/P2.",
        fontsize=8.8,
        color="#0F172A",
        va="top",
        linespacing=1.35,
    )

    # 7. Klauzula bezpieczeństwa
    draw_card(ax, 0.05, 0.036, 0.90, 0.074, facecolor="#FEE2E2", edgecolor="#DC2626", lw=1.4)
    ax.text(
        0.50,
        0.073,
        "UWAGA: Alarm NIE wycofuje pojazdu z ruchu i NIE dowodzi niezgodności\nz EN 50121 (pole bliskie ≠ pole dalekie 10 m).  |  DANE SYNTETYCZNE",
        fontsize=8.3,
        fontweight="bold",
        color="#991B1B",
        ha="center",
        va="center",
        linespacing=1.35,
    )

    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    out_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(out_dir, "maintenance_report.json")
    png_path = os.path.join(out_dir, "MOCKUP_Slajd7_Raport_P1P2.png")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(REPORT_DATA, f, ensure_ascii=False, indent=2)

    render_mockup_png(png_path)
    print(f"Zapisano JSON: {json_path}")
    print(f"Zapisano pionową makietę PNG: {png_path}")


if __name__ == "__main__":
    main()
