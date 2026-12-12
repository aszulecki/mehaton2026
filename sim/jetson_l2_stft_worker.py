"""Proces 2 EMC-Edge (NVIDIA Jetson Orin): asynchroniczny worker L2 STFT na zrzutach 1,6 MB.

DANE SYNTETYCZNE — moduł ilustruje analizę czasowo-częstotliwościową (STFT + kurtoza
+ crest factor) wyzwalaną wyłącznie na zrzutach zdarzeń z bufora kołowego RAM.
Rozróżnia zdarzenia przejściowe (łuk pantograf-sieć [R1]) od stacjonarnej degradacji
filtra CM (S03), degradacji bondingu (S04) oraz przypadków niejednoznacznych L2.
Nie zastępuje weryfikacji serwisowej ani badań normatywnych EN 50121.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import stft
from scipy.stats import kurtosis


L2_CONFIG = {
    "seed": 42,
    "fs_hz": 2_000_000.0,
    "n_samples": 16_384,          # 8.192 ms wycinek ze zrzutu 100 ms (1.6 MB @ 4 ch x 2 MS/s x 2 B)
    "stft_nperseg": 512,
    "stft_noverlap": 256,
    "kurtosis_arc_min": 8.0,
    "crest_arc_min": 5.5,
    "burst_ratio_arc_min_db": 8.0,
    "channel_dominance_db": 3.0,
    "ch4_external_max_db": 4.0,
    "output_dir": os.path.dirname(os.path.abspath(__file__)),
}


@dataclass
class L2DiagnosisResult:
    mode: str
    label: str
    ch1_kurtosis: float
    ch1_crest_factor: float
    stft_burst_ratio_db: float
    delta_ch1_hf_db: float
    delta_ch2_mid_db: float
    delta_ch3_hf_db: float
    delta_ch4_hf_db: float
    recommended_action: str
    disclaimer: str


def simulate_raw_event_dump(
    rng: np.random.Generator,
    mode: str = "normal_ref",
) -> np.ndarray:
    """Generuje 4-kanałowy surowy wycinek zrzutu zdarzenia (CH1..CH4, 2 MS/s)."""
    fs = L2_CONFIG["fs_hz"]
    n = L2_CONFIG["n_samples"]
    t = np.arange(n) / fs

    # Normalne tło falownika TC1 (BIN_2) na wszystkich 4 kanałach
    ph = rng.uniform(0.0, 2.0 * np.pi, 4)
    base = (
        0.045 * np.sin(2.0 * np.pi * 28_000.0 * t + ph[0])
        + 0.022 * np.sin(2.0 * np.pi * 92_000.0 * t + ph[1])
        + 0.011 * np.sin(2.0 * np.pi * 230_000.0 * t + ph[2])
        + 0.006 * np.sin(2.0 * np.pi * 510_000.0 * t + ph[3])
    )
    ch1 = rng.normal(0.0, 0.005, n) + 1.00 * base
    ch2 = rng.normal(0.0, 0.0045, n) + 0.64 * base
    ch3 = rng.normal(0.0, 0.0045, n) + 0.52 * base
    ch4 = rng.normal(0.0, 0.0040, n) + 0.07 * base

    if mode == "pantograph_arc":
        # 5 krótkich szerokopasmowych impulsów łukowych (~80 us każdy) w całym paśmie 10-800 kHz
        arc_centers = [1_800, 4_600, 7_900, 11_200, 14_300]
        pulse_env = np.zeros(n, dtype=float)
        width = 70.0
        idx = np.arange(n, dtype=float)
        for c in arc_centers:
            pulse_env += np.exp(-0.5 * ((idx - c) / width) ** 2)
        broadband = (
            0.42 * np.sin(2.0 * np.pi * 165_000.0 * t)
            + 0.36 * np.sin(2.0 * np.pi * 410_000.0 * t)
            + 0.28 * np.sin(2.0 * np.pi * 670_000.0 * t)
            + rng.normal(0.0, 0.22, n)
        )
        arc_sig = pulse_env * broadband
        ch1 += 0.90 * arc_sig
        ch2 += 0.75 * arc_sig
        ch3 += 0.85 * arc_sig
        ch4 += 0.70 * arc_sig  # widoczne też w strefie odniesienia APS

    elif mode == "filter_cm_degrad":
        # S03: stacjonarny wzrost składowych 180-620 kHz dominujący na CH1 (pigtail TC1)
        cm = (
            0.058 * np.sin(2.0 * np.pi * 265_000.0 * t + ph[0])
            + 0.052 * np.sin(2.0 * np.pi * 515_000.0 * t + ph[1])
            + rng.normal(0.0, 0.012, n)
        )
        ch1 += 1.25 * cm
        ch2 += 0.25 * cm
        ch3 += 0.85 * cm
        ch4 += 0.03 * cm

    elif mode == "bonding_degrad":
        # S04: stacjonarny wzrost 70-350 kHz dominujący na CH2 (taśma bondingu) + CH3
        bond = (
            0.062 * np.sin(2.0 * np.pi * 115_000.0 * t + ph[1])
            + 0.048 * np.sin(2.0 * np.pi * 240_000.0 * t + ph[2])
            + rng.normal(0.0, 0.010, n)
        )
        ch2 += 1.35 * bond
        ch3 += 0.90 * bond
        ch1 += 0.20 * bond
        ch4 += 0.03 * bond

    elif mode == "ambiguous_overlap":
        # Przypadek nierozróżnialny: zbliżony wzrost na CH1, CH2 i CH3 bez impulsów łukowych
        mix = (
            0.042 * np.sin(2.0 * np.pi * 125_000.0 * t + ph[0])
            + 0.042 * np.sin(2.0 * np.pi * 320_000.0 * t + ph[1])
            + rng.normal(0.0, 0.009, n)
        )
        ch1 += 0.95 * mix
        ch2 += 0.95 * mix
        ch3 += 0.90 * mix
        ch4 += 0.04 * mix

    elif mode != "normal_ref":
        raise ValueError(f"Nieznany tryb zrzutu L2: {mode}")

    signals = np.vstack([ch1, ch2, ch3, ch4])
    return np.clip(signals, -1.0, 1.0)


class JetsonL2DumpWorker:
    """Worker GPU/STFT Etapu II uruchamiany na zrzutach zdarzeń z bufora kołowego."""

    def __init__(self, ref_signals: np.ndarray) -> None:
        self.fs = L2_CONFIG["fs_hz"]
        self.ref_band_powers_db = self._extract_band_powers_db(ref_signals)

    def _compute_stft(self, signal_1d: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        freqs, times, zxx = stft(
            signal_1d - np.mean(signal_1d),
            fs=self.fs,
            window="hann",
            nperseg=L2_CONFIG["stft_nperseg"],
            noverlap=L2_CONFIG["stft_noverlap"],
            boundary=None,
            padded=False,
        )
        power = np.abs(zxx) ** 2
        return freqs, times, power

    def _extract_band_powers_db(self, signals: np.ndarray) -> dict[str, float]:
        powers = {}
        bands = {
            "ch1_hf": (0, 150_000.0, 800_000.0),
            "ch2_mid": (1, 50_000.0, 400_000.0),
            "ch3_hf": (2, 150_000.0, 800_000.0),
            "ch4_hf": (3, 150_000.0, 800_000.0),
        }
        for key, (ch_idx, f_lo, f_hi) in bands.items():
            freqs, _, pwr = self._compute_stft(signals[ch_idx])
            mask = (freqs >= f_lo) & (freqs <= f_hi)
            mean_pwr = float(np.mean(pwr[mask, :]))
            powers[key] = 10.0 * np.log10(max(mean_pwr, 1e-16))
        return powers

    def analyze_dump(self, signals: np.ndarray, mode_tag: str = "unknown") -> L2DiagnosisResult:
        """Analizuje 4-kanałowy zrzut surowy (STFT + kurtoza + crest factor) i zwraca hipotezę L2."""
        ch1 = signals[0]
        rms_ch1 = float(np.sqrt(np.mean(ch1 ** 2)))
        ch1_kurtosis = float(kurtosis(ch1, fisher=True))
        ch1_crest = float(np.max(np.abs(ch1)) / max(rms_ch1, 1e-12))

        freqs, _, pwr_ch1 = self._compute_stft(ch1)
        hf_mask = (freqs >= 150_000.0) & (freqs <= 800_000.0)
        # Moc chwilowa w paśmie 150-800 kHz w kolejnych oknach czasowych STFT
        inst_hf_pwr = np.mean(pwr_ch1[hf_mask, :], axis=0)
        p98 = float(np.percentile(inst_hf_pwr, 98.0))
        p50 = float(np.median(inst_hf_pwr))
        burst_ratio_db = 10.0 * np.log10(max(p98, 1e-16) / max(p50, 1e-16))

        cur_db = self._extract_band_powers_db(signals)
        d_ch1_hf = cur_db["ch1_hf"] - self.ref_band_powers_db["ch1_hf"]
        d_ch2_mid = cur_db["ch2_mid"] - self.ref_band_powers_db["ch2_mid"]
        d_ch3_hf = cur_db["ch3_hf"] - self.ref_band_powers_db["ch3_hf"]
        d_ch4_hf = cur_db["ch4_hf"] - self.ref_band_powers_db["ch4_hf"]

        if (
            ch1_kurtosis > L2_CONFIG["kurtosis_arc_min"]
            and ch1_crest > L2_CONFIG["crest_arc_min"]
            and burst_ratio_db > L2_CONFIG["burst_ratio_arc_min_db"]
        ):
            label = "PANTOGRAPH_ARC_TRANSIENT"
            action = (
                "Zdarzenie przejściowe (łuk pantograf–sieć, [R1]): nie eskalować jako awarii filtra CM; "
                "odnotować w logu (kontrola nakładki przy powtarzalności)."
            )
        elif (
            d_ch1_hf >= d_ch2_mid + L2_CONFIG["channel_dominance_db"]
            and d_ch4_hf < L2_CONFIG["ch4_external_max_db"]
        ):
            label = "L2_FILTER_CM_OR_SHIELD"
            action = (
                "Hipoteza L2: degradacja filtra CM / ekranu TC1 (stacjonarny wzrost CH1+CH3) — "
                "zaplanować weryfikację na przeglądzie P1/P2."
            )
        elif (
            d_ch2_mid >= d_ch1_hf + L2_CONFIG["channel_dominance_db"]
            and d_ch4_hf < L2_CONFIG["ch4_external_max_db"]
        ):
            label = "L2_BONDING_DEGRADATION"
            action = (
                "Hipoteza L2: degradacja połączenia wyrównawczego (bonding, wzrost CH2+CH3) — "
                "pomiar rezystancji na przeglądzie P1/P2."
            )
        else:
            label = "L2_AMBIGUOUS_REQUIRES_SERVICE"
            action = (
                "Hipoteza L2 niejednoznaczna — brak jednoznacznej separacji przyczyn; "
                "wymagana bezpośrednia weryfikacja serwisowa P1/P2."
            )

        return L2DiagnosisResult(
            mode=mode_tag,
            label=label,
            ch1_kurtosis=round(ch1_kurtosis, 2),
            ch1_crest_factor=round(ch1_crest, 2),
            stft_burst_ratio_db=round(burst_ratio_db, 2),
            delta_ch1_hf_db=round(d_ch1_hf, 2),
            delta_ch2_mid_db=round(d_ch2_mid, 2),
            delta_ch3_hf_db=round(d_ch3_hf, 2),
            delta_ch4_hf_db=round(d_ch4_hf, 2),
            recommended_action=action,
            disclaimer=(
                "Hipoteza L2 nie zastępuje weryfikacji serwisowej ani badania EN 50121; "
                "alarm nie wycofuje pojazdu z ruchu. DANE SYNTETYCZNE."
            ),
        )


def plot_stft_comparison(worker: JetsonL2DumpWorker, dumps: dict[str, np.ndarray],
                         results: dict[str, L2DiagnosisResult], out_path: str) -> None:
    """Renderuje 3 spektrogramy STFT (łuk pantografu vs filtr CM vs bonding)."""
    plt.rcParams.update({"font.size": 9.8, "axes.edgecolor": "#CBD5E1"})
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 5.4), sharey=True)

    panels = [
        ("pantograph_arc", 0, "A. Łuk pantograf–sieć (CH1)"),
        ("filter_cm_degrad", 0, "B. Degradacja filtra CM / ekranu (CH1)"),
        ("bonding_degrad", 1, "C. Degradacja bondingu (CH2)"),
    ]

    mesh_ref = None
    for ax, (mode, ch_idx, title) in zip(axes, panels):
        freqs, times, pwr = worker._compute_stft(dumps[mode][ch_idx])
        f_mask = (freqs >= 10_000.0) & (freqs <= 800_000.0)
        f_khz = freqs[f_mask] / 1000.0
        t_ms = times * 1000.0
        pwr_db = 10.0 * np.log10(np.maximum(pwr[f_mask, :], 1e-13))

        mesh_ref = ax.pcolormesh(t_ms, f_khz, pwr_db, shading="auto", cmap="inferno", vmin=-110, vmax=-35)
        res = results[mode]
        ax.set_title(
            f"{title}\nWerdykt: {res.label}\n"
            f"(kurtoza={res.ch1_kurtosis:.1f}, crest={res.ch1_crest_factor:.1f}, burst={res.stft_burst_ratio_db:.1f} dB)",
            fontweight="bold",
            fontsize=9.2,
            pad=8,
        )
        ax.set_xlabel("Czas w wycinku zrzutu [ms]", fontweight="bold")
        if ch_idx == 0 and mode == "pantograph_arc":
            ax.set_ylabel("Częstotliwość [kHz] (pasmo AA 10–800 kHz)", fontweight="bold")

    plt.subplots_adjust(top=0.81, bottom=0.17, left=0.06, right=0.90, wspace=0.10)
    cax = fig.add_axes([0.915, 0.17, 0.014, 0.64])
    cbar = fig.colorbar(mesh_ref, cax=cax)
    cbar.set_label("Moc STFT [dB ref.]", fontweight="bold")

    fig.suptitle(
        "EMC-Edge (Jetson Orin — Proces 2 GPU/STFT): analiza zrzutów zdarzeń 1,6 MB",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        y=0.97,
    )
    fig.text(
        0.5,
        0.02,
        "DANE SYNTETYCZNE — ilustracja Procesu 2 (Jetson L2 STFT na zrzucie 1,6 MB; nie jest dowodem skuteczności eksploatacyjnej)",
        ha="center",
        fontsize=8.6,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FEE2E2", edgecolor="#FCA5A5"),
    )

    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def run_l2_demo() -> dict:
    rng = np.random.default_rng(L2_CONFIG["seed"])
    ref_dump = simulate_raw_event_dump(rng, mode="normal_ref")
    worker = JetsonL2DumpWorker(ref_dump)

    modes = ["pantograph_arc", "filter_cm_degrad", "bonding_degrad", "ambiguous_overlap"]
    dumps = {m: simulate_raw_event_dump(rng, mode=m) for m in modes}
    results = {m: worker.analyze_dump(dumps[m], mode_tag=m) for m in modes}

    out_dir = L2_CONFIG["output_dir"]
    png_path = os.path.join(out_dir, "FIG_Jetson_L2_STFT_Luk_vs_Filtr.png")
    json_path = os.path.join(out_dir, "jetson_l2_analysis.json")

    plot_stft_comparison(worker, dumps, results, png_path)
    payload = {m: asdict(r) for m, r in results.items()}
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    print("DANE SYNTETYCZNE — Proces 2 (Jetson Orin STFT L2 Worker):")
    for m, r in results.items():
        print(
            f"  {m:18s} -> {r.label:30s} | kurt={r.ch1_kurtosis:6.2f} | "
            f"crest={r.ch1_crest_factor:4.2f} | burst={r.stft_burst_ratio_db:5.2f} dB | "
            f"dCH1={r.delta_ch1_hf_db:+5.2f} dB | dCH2={r.delta_ch2_mid_db:+5.2f} dB"
        )
    print(f"Zapisano wykres STFT: {png_path}")
    print(f"Zapisano analizę L2 JSON: {json_path}")
    return payload


if __name__ == "__main__":
    run_l2_demo()
