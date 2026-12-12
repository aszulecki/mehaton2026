"""Symulacja DSP Edge oraz algorytmu detekcji L1 dla reprezentatywnego węzła W1.

DANE SYNTETYCZNE — skrypt służy wyłącznie ilustracji zasady działania
pipeline'u Edge, warunkowej bazy referencyjnej TCMS, detekcji L1 (Mahalanobis,
EWMA/CUSUM na zamrożonej bazie), kontroli jakości i granic pasma/obserwowalności.
Nie służy do wyznaczania skuteczności eksploatacyjnej.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.signal.windows import hann
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# =============================================================================
# CONFIG — parametry spójne z ustaleniami zespołu (Checkpoint 1: 11:30)
# =============================================================================
CONFIG = {
    "seed": 42,
    "vehicle_type": "EZT 3-członowy — Węzeł W1 (Człon A, przekształtnik TC1)",
    "baseline_version": "v1.3-FROZEN",
    "fs_hz": 2_000_000.0,       # 2 MS/s na kanał (1 węzeł = 57.6 GB/h, 2 węzły = 115.2 GB/h surowo)
    "n_fft": 2048,              # okno 1.024 ms, df ≈ 976.6 Hz
    "f_cutoff_hz": 800_000.0,   # filtr antyaliasingowy (powyżej 800 kHz: brak pokrycia S10)
    "adc_full_scale": 1.0,
    "bands_khz": {
        "B1 (10-50 kHz)": (10_000.0, 50_000.0),
        "B2 (50-150 kHz)": (50_000.0, 150_000.0),
        "B3 (150-400 kHz)": (150_000.0, 400_000.0),
        "B4 (400-800 kHz)": (400_000.0, 800_000.0),
    },
    "train_windows_per_bin": 120,
    "ridge_alpha": 0.15,
    "mahalanobis_threshold": 8.0,
    "clip_ratio_limit": 0.01,
    "rms_min_limit": 0.0012,
    "ext_ref_delta_db_limit": 6.0,
    "ext_ref_dominance_db": 4.0,
    "ewma_lambda": 0.25,
    "cusum_k": 2.2,
    "cusum_h": 35.0,
    "output_dir": os.path.dirname(os.path.abspath(__file__)),
}

# Definicje 4 binów stanów pracy z TCMS (Read-Only, fizycznie odcięte TX)
TCMS_BINS = {
    "BIN_0": {
        "label": "Postój / jałowy",
        "load": 0.10,
        "f_pwm": 1_200.0,
        "hvac": 0,
        "hf_gain": 0.25,
    },
    "BIN_1": {
        "label": "Rozruch / jazda średnia",
        "load": 0.55,
        "f_pwm": 1_800.0,
        "hvac": 0,
        "hf_gain": 0.75,
    },
    "BIN_2": {
        "label": "Jazda wysoka moc + HVAC",
        "load": 0.85,
        "f_pwm": 2_400.0,
        "hvac": 1,
        "hf_gain": 1.20,
    },
    "BIN_3": {
        "label": "Hamowanie rekuperacyjne",
        "load": 0.65,
        "f_pwm": 3_000.0,
        "hvac": 1,
        "hf_gain": 0.95,
    },
}

STATUS_CODES = {
    "OK": 0,
    "AMBIGUOUS": 1,
    "SENSOR_FAULT": 2,
    "ANOMALY": 3,
}


@dataclass
class BinModel:
    mean: np.ndarray
    inv_cov: np.ndarray
    ch1_hf_mean: float
    ch4_hf_mean: float


def simulate_window_signals(
    rng: np.random.Generator,
    bin_id: str,
    mode: str = "normal",
    degrad_level: float = 1.0,
) -> np.ndarray:
    """Generuje 4-kanałowe okno czasowe dla W1:
    CH1 (HFCT-1 wyjście TC1), CH2 (HFCT-2 bonding), CH3 (Pasywna sonda pola H), CH4 (Odniesienie/APS).
    """
    fs = CONFIG["fs_hz"]
    n = CONFIG["n_fft"]
    t = np.arange(n) / fs
    params = TCMS_BINS[bin_id]

    load = params["load"]
    f_pwm = params["f_pwm"]
    hvac = params["hvac"]
    hf = params["hf_gain"]

    # Szum własny torów
    ch1 = rng.normal(0.0, 0.0055, n)
    ch2 = rng.normal(0.0, 0.0048, n)
    ch3 = rng.normal(0.0, 0.0048, n)
    ch4 = rng.normal(0.0, 0.0040, n)

    ph = rng.uniform(0, 2 * np.pi, 4)
    # Normalna sygnatura TC1 + kontekst HVAC w APS
    sig_b1 = (0.015 + 0.045 * load) * np.sin(2 * np.pi * (12 * f_pwm) * t + ph[0])
    sig_b1 += (0.010 + 0.025 * hvac) * np.sin(2 * np.pi * 37_000.0 * t + ph[1])
    sig_b2 = (0.010 + 0.030 * hf) * np.sin(2 * np.pi * 88_000.0 * t + ph[2])
    sig_b3 = (0.006 + 0.014 * hf) * np.sin(2 * np.pi * 230_000.0 * t + ph[3])
    sig_b4 = (0.003 + 0.007 * hf) * np.sin(2 * np.pi * 510_000.0 * t + ph[0])

    base_drive = sig_b1 + sig_b2 + sig_b3 + sig_b4
    ch1 += 1.00 * base_drive
    ch2 += 0.65 * base_drive + 0.010 * hvac * np.sin(2 * np.pi * 64_000.0 * t + ph[1])
    ch3 += 0.55 * base_drive
    # CH4 w strefie APS (>= 2.5 m od TC1): mały przesłuch TC1 + własny ślad HVAC w B1
    ch4 += 0.07 * base_drive + 0.014 * hvac * np.sin(2 * np.pi * 37_000.0 * t + ph[1])

    if mode == "degradation":
        # S03/S08: degradacja filtra CM / ekranu w paśmie 150-650 kHz (zgodnie z Nyquistem przy 2 MS/s)
        fault_hf = degrad_level * (
            0.052 * np.sin(2 * np.pi * 265_000.0 * t + rng.uniform(0, 2 * np.pi))
            + 0.046 * np.sin(2 * np.pi * 520_000.0 * t + rng.uniform(0, 2 * np.pi))
            + 0.025 * np.sin(2 * np.pi * 610_000.0 * t + rng.uniform(0, 2 * np.pi))
            + rng.normal(0.0, 0.014, n)
        )
        ch1 += 1.10 * fault_hf
        ch2 += 0.78 * fault_hf
        ch3 += 0.85 * fault_hf
        ch4 += 0.05 * fault_hf

    elif mode == "external_rf":
        # S05: obcy nadajnik / inny pociąg (silny sygnał RF 310 kHz w strefie APS CH4)
        ext_sig = 0.14 * np.sin(2 * np.pi * 310_000.0 * t + rng.uniform(0, 2 * np.pi))
        ext_sig += 0.04 * np.sin(2 * np.pi * 620_000.0 * t + rng.uniform(0, 2 * np.pi))
        ch4 += 1.00 * ext_sig
        ch3 += 0.45 * ext_sig
        ch1 += 0.04 * ext_sig
        ch2 += 0.05 * ext_sig

    elif mode == "sensor_fault":
        # S07: awaria / nasycenie ADC na CH3 (pasywna sonda pola H)
        ch3 = 1.65 * ch3 + 0.96 * np.sin(2 * np.pi * 25_000.0 * t) + 0.35

    signals = np.vstack([ch1, ch2, ch3, ch4])
    signals = np.clip(signals, -CONFIG["adc_full_scale"], CONFIG["adc_full_scale"])
    return signals


def compute_psd(signal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Okno Hanna + rFFT -> jednostronna gęstość widmowa mocy PSD."""
    fs = CONFIG["fs_hz"]
    n = CONFIG["n_fft"]
    win = hann(n, sym=False)
    win_norm = np.sum(win ** 2)
    freqs = rfftfreq(n, d=1.0 / fs)
    xw = (signal - np.mean(signal)) * win
    spectrum = rfft(xw)
    psd = (np.abs(spectrum) ** 2) / (fs * win_norm)
    return freqs, psd


def extract_edge_features(signals: np.ndarray) -> dict:
    """Pipeline Edge: oknowanie Hanna -> rFFT/PSD -> energia w podpasmach + sanity."""
    n = CONFIG["n_fft"]
    band_energies_db = np.zeros((4, len(CONFIG["bands_khz"])))
    rms = np.sqrt(np.mean(signals ** 2, axis=1))
    clip_ratio = np.mean(np.abs(signals) >= 0.98 * CONFIG["adc_full_scale"], axis=1)

    for ch in range(4):
        freqs, psd = compute_psd(signals[ch])
        df = freqs[1] - freqs[0]
        for b_idx, (_, (f_lo, f_hi)) in enumerate(CONFIG["bands_khz"].items()):
            mask = (freqs >= f_lo) & (freqs < f_hi)
            energy = np.sum(psd[mask]) * df
            band_energies_db[ch, b_idx] = 10.0 * np.log10(max(energy, 1e-14))

    feature_vec = band_energies_db[:3, :].ravel()
    ch1_hf_db = float(np.mean(band_energies_db[0, 2:]))
    ch4_hf_db = float(np.mean(band_energies_db[3, 2:]))

    return {
        "feature_vec": feature_vec,
        "band_energies_db": band_energies_db,
        "ch1_hf_db": ch1_hf_db,
        "ch4_hf_db": ch4_hf_db,
        "rms": rms,
        "clip_ratio": clip_ratio,
    }


def calibrate_frozen_baseline(rng: np.random.Generator) -> dict[str, BinModel]:
    """Buduje i zamraża warunkową bazę referencyjną L1 dla stanów TCMS."""
    models: dict[str, BinModel] = {}
    n_train = CONFIG["train_windows_per_bin"]

    for bin_id in TCMS_BINS:
        feats, ch1_vals, ch4_vals = [], [], []
        for _ in range(n_train):
            sig = simulate_window_signals(rng, bin_id, mode="normal")
            ext = extract_edge_features(sig)
            feats.append(ext["feature_vec"])
            ch1_vals.append(ext["ch1_hf_db"])
            ch4_vals.append(ext["ch4_hf_db"])

        x_mat = np.vstack(feats)
        mean = np.mean(x_mat, axis=0)
        cov = np.cov(x_mat, rowvar=False) + CONFIG["ridge_alpha"] * np.eye(x_mat.shape[1])
        inv_cov = np.linalg.inv(cov)
        models[bin_id] = BinModel(
            mean=mean,
            inv_cov=inv_cov,
            ch1_hf_mean=float(np.mean(ch1_vals)),
            ch4_hf_mean=float(np.mean(ch4_vals)),
        )
    return models


def evaluate_window_with_cusum(
    ext: dict,
    bin_id: str,
    models: dict[str, BinModel],
    prev_ewma: float,
    prev_cusum: float,
) -> tuple[int, float, float, float]:
    """Zwraca (status_code, dm, ewma, cusum) z bramkowaniem S07 i S05 przed akumulacją CUSUM."""
    model = models[bin_id]
    diff = ext["feature_vec"] - model.mean
    dm = float(np.sqrt(diff.T @ model.inv_cov @ diff))
    residual_hf = ext["ch1_hf_db"] - model.ch1_hf_mean

    # Priorytet 1: Sanity checks czujników CH1-CH3 (S07) — nie dopuszczaj uszkodzonych próbek do CUSUM
    if np.any(ext["clip_ratio"][:3] > CONFIG["clip_ratio_limit"]) or np.any(
        ext["rms"][:3] < CONFIG["rms_min_limit"]
    ):
        return STATUS_CODES["SENSOR_FAULT"], dm, prev_ewma, prev_cusum

    # Priorytet 2: Odsiewanie zakłóceń zewnętrznych kanałem CH4 / APS (S05)
    ch4_delta = ext["ch4_hf_db"] - model.ch4_hf_mean
    if (
        ch4_delta > CONFIG["ext_ref_delta_db_limit"]
        and (ch4_delta - residual_hf) > CONFIG["ext_ref_dominance_db"]
    ):
        return STATUS_CODES["AMBIGUOUS"], dm, prev_ewma, prev_cusum

    # Aktualizacja EWMA i CUSUM wyłącznie na wiarygodnych, odfiltrowanych oknach
    lam = CONFIG["ewma_lambda"]
    ewma = lam * residual_hf + (1.0 - lam) * prev_ewma
    cusum = max(0.0, prev_cusum + (residual_hf - CONFIG["cusum_k"]))

    # Priorytet 3: Skok (Mahalanobis) LUB dryft/powolna degradacja (CUSUM na zamrożonej bazie)
    if dm > CONFIG["mahalanobis_threshold"] or cusum >= CONFIG["cusum_h"]:
        return STATUS_CODES["ANOMALY"], dm, ewma, cusum

    return STATUS_CODES["OK"], dm, ewma, cusum


def run_fig1_timeline(
    rng: np.random.Generator, models: dict[str, BinModel]
) -> dict:
    """Generuje 180 okien dla W1 ilustrujących S01/S02, S05, S07 oraz narastającą S03/S08."""
    # Strefa 5: narastająca degradacja od 0.22 do 1.05, by pokazać wczesne zadziałanie CUSUM + skok D_M
    deg_ramps = np.linspace(0.22, 1.05, 40)
    schedule = (
        [("BIN_1", "normal", 0.0)] * 28
        + [("BIN_2", "normal", 0.0)] * 18
        + [("BIN_3", "normal", 0.0)] * 18
        + [("BIN_0", "normal", 0.0)] * 14
        + [("BIN_1", "normal", 0.0)] * 12
        + [("BIN_1", "external_rf", 0.0)] * 25
        + [("BIN_1", "sensor_fault", 0.0)] * 25
        + [("BIN_1", "degradation", float(d)) for d in deg_ramps]
    )

    ch1_hf, ch4_hf, dm_vals, ewma_vals, cusum_vals, statuses = [], [], [], [], [], []
    ewma_cur, cusum_cur = 0.0, 0.0

    for bin_id, mode, deg in schedule:
        sig = simulate_window_signals(rng, bin_id, mode=mode, degrad_level=deg)
        ext = extract_edge_features(sig)
        status, dm, ewma_cur, cusum_cur = evaluate_window_with_cusum(
            ext, bin_id, models, ewma_cur, cusum_cur
        )
        ch1_hf.append(ext["ch1_hf_db"])
        ch4_hf.append(ext["ch4_hf_db"])
        dm_vals.append(dm)
        ewma_vals.append(ewma_cur)
        cusum_vals.append(cusum_cur)
        statuses.append(status)

    return {
        "n": len(schedule),
        "ch1_hf": np.array(ch1_hf),
        "ch4_hf": np.array(ch4_hf),
        "dm": np.array(dm_vals),
        "ewma": np.array(ewma_vals),
        "cusum": np.array(cusum_vals),
        "status": np.array(statuses),
    }


def compute_average_psd_profiles(rng: np.random.Generator) -> dict:
    """Oblicza uśrednione widma PSD kanału CH1 (HFCT-1) dla normalnej pracy vs S03."""
    n_avg = 45
    psd_norm_acc = None
    psd_deg_acc = None
    freqs_khz = None

    for _ in range(n_avg):
        sig_n = simulate_window_signals(rng, "BIN_1", mode="normal")
        freqs, p_n = compute_psd(sig_n[0])
        sig_d = simulate_window_signals(rng, "BIN_1", mode="degradation", degrad_level=1.0)
        _, p_d = compute_psd(sig_d[0])

        if psd_norm_acc is None:
            freqs_khz = freqs / 1000.0
            psd_norm_acc = p_n
            psd_deg_acc = p_d
        else:
            psd_norm_acc += p_n
            psd_deg_acc += p_d

    psd_norm_db = 10.0 * np.log10(np.maximum(psd_norm_acc / n_avg, 1e-16))
    psd_deg_db = 10.0 * np.log10(np.maximum(psd_deg_acc / n_avg, 1e-16))

    # Lekka imitacja tłumienia filtra antyaliasingowego powyżej 800 kHz dla wizualizacji S10
    aa_atten = np.where(freqs_khz > 800.0, -0.14 * (freqs_khz - 800.0), 0.0)
    return {
        "freqs_khz": freqs_khz,
        "psd_norm_db": psd_norm_db + aa_atten,
        "psd_deg_db": psd_deg_db + aa_atten,
    }


def plot_fig1_slide4(data: dict, out_path: str) -> None:
    """FIG1 pod Slajd 4 (~65% szerokości po prawej): kompaktowe, duże fonty, zero kolizji."""
    plt.rcParams.update({"font.size": 10.5, "axes.edgecolor": "#CBD5E1"})
    fig, (ax1, ax2, ax3) = plt.subplots(
        3,
        1,
        figsize=(10.8, 7.2),
        sharex=True,
        gridspec_kw={"height_ratios": [2.2, 2.3, 0.95], "hspace": 0.14},
    )

    x = np.arange(data["n"])
    zones = [
        (0, 28, "#F8FAFC", "1. Baza\n(BIN_1)"),
        (28, 90, "#EFF6FF", "2. Zmiana trybu TCMS / PWM\n(S01/S02: brak alarmu)"),
        (90, 115, "#FEFCE8", "3. Obcy sygnał CH4\n(S05: niejednozn.)"),
        (115, 140, "#FEF2F2", "4. Awaria CH3\n(S07: sanity)"),
        (140, 180, "#FFF7ED", "5. Degradacja CM\n(S03/S08: narast.)"),
    ]

    for ax in (ax1, ax2, ax3):
        for start, end, color, _ in zones:
            ax.axvspan(start, end, color=color, alpha=0.9, zorder=0)
            ax.axvline(start, color="#94A3B8", linestyle=":", linewidth=0.9, zorder=1)
        ax.grid(True, linestyle="--", alpha=0.35, zorder=1)

    # Panel 1: Energia HF na W1 (CH1 vs CH4)
    ax1.plot(x, data["ch1_hf"], color="#1D4ED8", lw=2.0, label="CH1 (HFCT pigtail ekranu TC1, 150–800 kHz)")
    ax1.plot(x, data["ch4_hf"], color="#0D9488", lw=1.7, ls="--", label="CH4 (Odniesienie APS ≥2,5 m — tło/obce)")
    ax1.set_ylabel("Energia HF [dB]", fontweight="bold", color="#0F172A")
    ax1.set_ylim(-67, -12)
    ax1.legend(loc="lower left", ncol=2, frameon=True, facecolor="white", framealpha=0.95, fontsize=8.8)

    for start, end, _, label in zones:
        ax1.text(
            (start + end) / 2,
            -14.0,
            label,
            ha="center",
            va="top",
            fontsize=8.2,
            fontweight="bold",
            color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#CBD5E1", alpha=0.95),
        )

    # Panel 2: D_M (lewa oś) + CUSUM (prawa oś) na zamrożonej bazie
    ax2.plot(
        x,
        data["dm"],
        color="#0F172A",
        lw=2.0,
        label=f"Mahalanobis D_M(x | TCMS, {CONFIG['baseline_version']})",
    )
    ax2.axhline(
        CONFIG["mahalanobis_threshold"],
        color="#2563EB",
        ls="--",
        lw=1.4,
        label=f"Próg D_M (τ_M = {CONFIG['mahalanobis_threshold']:.0f})",
    )
    ax2.set_ylabel("Odległość D_M [-]", fontweight="bold", color="#0F172A")
    ax2.set_ylim(0, max(98.0, float(np.max(data["dm"])) * 1.12))

    ax2_r = ax2.twinx()
    ax2_r.plot(
        x,
        data["cusum"],
        color="#DC2626",
        lw=2.2,
        label="CUSUM (zamrożona baza, trend S08)",
    )
    ax2_r.axhline(
        CONFIG["cusum_h"],
        color="#DC2626",
        ls=":",
        lw=1.5,
        label=f"Próg CUSUM (h = {CONFIG['cusum_h']:.0f})",
    )
    ax2_r.set_ylabel("CUSUM [-]", fontweight="bold", color="#B91C1C")
    ax2_r.tick_params(axis="y", labelcolor="#B91C1C")
    ax2_r.set_ylim(0, max(40.0, float(np.max(data["cusum"])) * 1.15))

    lines_l, labels_l = ax2.get_legend_handles_labels()
    lines_r, labels_r = ax2_r.get_legend_handles_labels()
    ax2.legend(lines_l + lines_r, labels_l + labels_r, loc="upper left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.95)

    ax2.annotate(
        "Zmiana TCMS: surowe CH1\nskacze, lecz D_M i CUSUM\npozostają pod progiem",
        xy=(45, 2.0),
        xytext=(31, 28),
        fontsize=8.1,
        color="#1E3A8A",
        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=1.1),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#EFF6FF", edgecolor="#93C5FD"),
    )
    ax2.annotate(
        "Bramka jakości:\nS05/S07 odfiltrowane\n(CUSUM zamrożone = 0)",
        xy=(115, 2.5),
        xytext=(66, 56),
        fontsize=8.1,
        color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.1),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEFCE8", edgecolor="#FCD34D"),
    )

    # Panel 3: Pasek 4 statusów utrzymaniowych
    status_colors = {0: "#16A34A", 1: "#EAB308", 2: "#64748B", 3: "#DC2626"}
    for i, st in enumerate(data["status"]):
        ax3.axvspan(i - 0.5, i + 0.5, color=status_colors[int(st)], alpha=0.92, zorder=2)

    ax3.set_yticks([])
    ax3.set_ylabel("Status\nL1", fontweight="bold", color="#0F172A")
    ax3.set_xlabel("Kolejne okna pomiarowe — Węzeł W1 (FPGA/SoC: N = 2048 @ 2 MS/s, okna cech 100 ms)", fontweight="bold")
    ax3.set_xlim(0, data["n"] - 1)

    legend_patches = [
        mpatches.Patch(color="#16A34A", label="Brak anomalii"),
        mpatches.Patch(color="#EAB308", label="Niejednoznaczny (S05)"),
        mpatches.Patch(color="#64748B", label="Awaria monitoringu (S07)"),
        mpatches.Patch(color="#DC2626", label="Podejrzenie anomalii (P1/P2)"),
    ]
    ax3.legend(handles=legend_patches, loc="center", ncol=4, frameon=True, facecolor="white", framealpha=0.95, fontsize=8.4)

    fig.suptitle(
        "Węzeł W1 (Człon A): Warunkowa detekcja L1 (Mahalanobis + zamrożony CUSUM)",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        y=0.97,
    )
    fig.text(
        0.5,
        0.014,
        "DANE SYNTETYCZNE — ilustracja zasady działania (nie potwierdzają skuteczności eksploatacyjnej; pole bliskie ≠ pole dalekie 10 m)",
        ha="center",
        fontsize=8.6,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FEE2E2", edgecolor="#FCA5A5"),
    )

    plt.subplots_adjust(top=0.91, bottom=0.11, left=0.08, right=0.92)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_fig2_slide5(psd_data: dict, out_path: str) -> None:
    """FIG2 pod Slajd 5 (~40% szerokości po prawej): pionowy układ PSD (S10) + kontrprzykład."""
    plt.rcParams.update({"font.size": 10.0, "axes.edgecolor": "#CBD5E1"})
    fig, (axT, axB) = plt.subplots(
        2,
        1,
        figsize=(7.2, 7.8),
        gridspec_kw={"height_ratios": [1.05, 1.0], "hspace": 0.36},
    )

    # Panel górny: Widmo PSD CH1 + luki pokrycia S10 (< 10 kHz, > 800 kHz, wózek)
    fk = psd_data["freqs_khz"]
    mask_pos = fk >= 1.0
    fk = fk[mask_pos]
    p_norm = psd_data["psd_norm_db"][mask_pos]
    p_deg = psd_data["psd_deg_db"][mask_pos]

    axT.axvspan(0, 10, facecolor="#CBD5E1", alpha=0.85, zorder=0)
    axT.axvspan(10, 800, facecolor="#EFF6FF", alpha=0.6, zorder=0)
    axT.axvspan(800, 1000, facecolor="#E2E8F0", alpha=0.85, hatch="//", edgecolor="#94A3B8", zorder=0)
    axT.axvline(10, color="#64748B", ls=":", lw=1.2, zorder=2)
    axT.axvline(800, color="#475569", ls="-.", lw=1.6, zorder=2)

    axT.plot(fk, p_norm, color="#1D4ED8", lw=1.5, label="Normalna praca (baza v1.3, BIN_1)")
    axT.plot(fk, p_deg, color="#DC2626", lw=1.6, alpha=0.9, label="Degradacja filtra CM (S03: 150–650 kHz)")

    axT.annotate(
        "S03: zmiana widma CM (150–650 kHz)\n(bez pom. tłumienia we/wy filtra)",
        xy=(520, -58),
        xytext=(95, -48),
        fontsize=8.1,
        fontweight="bold",
        color="#991B1B",
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEF2F2", edgecolor="#FCA5A5"),
    )
    axT.text(
        900,
        -62,
        "S10 — brak pokrycia:\n< 10 kHz\n0,8–30 MHz\n> 30 MHz\n+ wózek / szczotki",
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color="#334155",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#64748B"),
    )

    axT.set_title("Widmo PSD na CH1 (pigtail ekranu TC1) i luki pokrycia S10", fontweight="bold", fontsize=10.8, pad=8)
    axT.set_xlabel("Częstotliwość [kHz] (Nyquist = 1000 kHz @ fs = 2 MS/s)", fontweight="bold")
    axT.set_ylabel("PSD [dB/Hz ref.]", fontweight="bold")
    axT.set_xlim(0, 1000)
    axT.set_ylim(-112, -38)
    axT.grid(True, ls="--", alpha=0.35)
    axT.legend(loc="lower left", fontsize=8.4, frameon=True, facecolor="white", framealpha=0.95)

    # Panel dolny: Kontrprzykład nieidentyfikowalności y = a*s vs z = b*s
    t_steps = np.arange(0, 40)
    s_val = np.ones_like(t_steps, dtype=float)
    y_local = 1.0 * s_val
    z_far = np.where(t_steps >= 20, 2.0, 1.0) * s_val

    axB.axvspan(20, 39, color="#FFF7ED", alpha=0.85, zorder=0)
    axB.axvline(20, color="#64748B", ls="-.", lw=1.3)
    axB.step(t_steps, y_local, where="post", color="#1D4ED8", lw=2.5, label="Czujnik lokalny: y = a·s (a=1, s=1 → y=1)")
    axB.step(t_steps, z_far, where="post", color="#EA580C", lw=2.5, ls="--", label="Emisja 10 m: z = b·s (b: 1 → 2)")

    axB.annotate(
        "Zmiana drogi propagacji (b: 1 → 2)\nnp. uszkodzenie po drugiej stronie ekranu (S04)",
        xy=(20, 2.0),
        xytext=(2.0, 2.18),
        fontsize=8.2,
        fontweight="bold",
        color="#9A3412",
        arrowprops=dict(arrowstyle="->", color="#EA580C", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#FDBA74"),
    )
    axB.text(
        29.5,
        0.52,
        "Lokalnie y = 1 (stabilne),\nemisja 10 m wzrosła 2×!\nPole bliskie ≠ pole dalekie",
        ha="center",
        fontsize=8.5,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF2F2", edgecolor="#FCA5A5"),
    )

    axB.set_title("Kontrprzykład identyfikowalności (model umowny y = a·s, z = b·s)", fontweight="bold", fontsize=11.0, pad=8)
    axB.set_xlabel("Krok obserwacji [-] (wartości bezwymiarowe)", fontweight="bold")
    axB.set_ylabel("Wartość bezwymiarowa [-]", fontweight="bold")
    axB.set_xlim(0, 39)
    axB.set_ylim(0.0, 2.75)
    axB.grid(True, ls="--", alpha=0.35)
    axB.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.95)

    fig.text(
        0.5,
        0.012,
        "DANE SYNTETYCZNE — ilustracja granic pasma S10 i identyfikowalności (nie potwierdzają skuteczności)",
        ha="center",
        fontsize=8.2,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#FEE2E2", edgecolor="#FCA5A5"),
    )

    plt.subplots_adjust(top=0.94, bottom=0.11, left=0.12, right=0.96)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    rng = np.random.default_rng(CONFIG["seed"])
    models = calibrate_frozen_baseline(rng)

    timeline = run_fig1_timeline(rng, models)
    psd_data = compute_average_psd_profiles(rng)

    out_dir = CONFIG["output_dir"]
    fig1_path = os.path.join(out_dir, "FIG1_Slajd4_L1_W1.png")
    fig2_path = os.path.join(out_dir, "FIG2_Slajd5_PSD_i_Kontrprzyklad.png")

    plot_fig1_slide4(timeline, fig1_path)
    plot_fig2_slide5(psd_data, fig2_path)

    print("DANE SYNTETYCZNE — podsumowanie symulacji W1:")
    print(f"  Baza referencyjna: {CONFIG['baseline_version']} ({len(TCMS_BINS)} biny TCMS)")
    print(f"  Strefa 1 (normalna praca): {np.unique(timeline['status'][:28]).tolist()}")
    print(f"  Strefa 2 (S01/S02 zmiana TCMS): {np.unique(timeline['status'][28:90]).tolist()}")
    print(f"  Strefa 3 (S05 zakłócenie CH4): {np.unique(timeline['status'][90:115]).tolist()}")
    print(f"  Strefa 4 (S07 awaria CH3): {np.unique(timeline['status'][115:140]).tolist()}")
    print(f"  Strefa 5 (S03/S08 degradacja CM): {np.unique(timeline['status'][140:180]).tolist()}")
    print(f"  CUSUM końcowy w strefie 5: {timeline['cusum'][-1]:.2f} (próg h={CONFIG['cusum_h']})")
    print(f"  Zapisano: {fig1_path}")
    print(f"  Zapisano: {fig2_path}")


if __name__ == "__main__":
    main()
