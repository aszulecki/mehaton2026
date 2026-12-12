"""Uniwersalny silnik DSP Edge + ML Benchmark (Tramwaj / Metro / EZT 3-członowy).

DANE SYNTETYCZNE — moduł służy wyłącznie ilustracji działania uniwersalnego
pipeline'u L1 dla wielu typów pojazdów szynowych (konfigurowalnego profilem),
ciągłej kalibracji TCMS -> EMC oraz uczciwego porównania metod:
  1. KMeans + Warunkowy Mahalanobis + Zamrożony CUSUM (baza statystyczna)
  2. Isolation Forest (punktowy ML nienadzorowany)
  3. MLPRegressor (ciągły TCMS -> EMC) + Zamrożony CUSUM (hybryda ML + statystyka)

Nie służy do wyznaczania skuteczności eksploatacyjnej w ruchu ani nie dowodzi
zgodności z normą EN 50121 (pole bliskie != pole dalekie 10 m).
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import time
from collections import deque
from dataclasses import asdict, dataclass
import warnings

import matplotlib.pyplot as plt
import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.signal.windows import hann
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


# =============================================================================
# 1. WSPÓLNE PARAMETRY DSP EDGE I PROFILE POJAZDÓW
# =============================================================================
DSP_CONFIG = {
    "seed": 42,
    "fs_hz": 2_000_000.0,       # 2 MS/s na kanał (Nyquist = 1 MHz)
    "n_fft": 2048,              # okno 1.024 ms, df ≈ 976.6 Hz
    "f_cutoff_hz": 800_000.0,   # filtr antyaliasingowy przed ADC (>800 kHz: S10)
    "adc_full_scale": 1.0,
    "bands_khz": {
        "B1 (10-50 kHz)": (10_000.0, 50_000.0),
        "B2 (50-150 kHz)": (50_000.0, 150_000.0),
        "B3 (150-400 kHz)": (150_000.0, 400_000.0),
        "B4 (400-800 kHz)": (400_000.0, 800_000.0),
    },
    "train_windows": 260,
    "val_windows": 140,
    "ridge_alpha": 0.15,
    "clip_ratio_limit": 0.01,
    "rms_min_limit": 0.0012,
    "ext_ch4_delta_db": 6.0,
    "ext_ch4_dom_db": 3.5,
    "w2_sync_delta_db": 4.5,
    "w2_sync_diff_db": 3.5,
    "output_dir": os.path.dirname(os.path.abspath(__file__)),
}

STATUS_OK = "BRAK_WYKRYTEJ_ANOMALII"
STATUS_ANOMALY = "PODEJRZENIE_ANOMALII"
STATUS_AMBIGUOUS = "WYNIK_NIEJEDNOZNACZNY"
STATUS_FAULT = "AWARIA_MONITORINGU"


@dataclass(frozen=True)
class EdgeHardwareTarget:
    """Docelowa konfiguracja sprzętowa EMC-Edge i węzłów pod pudłem."""

    edge_platform: str
    node_frontend: str
    deployment_note: str


@dataclass(frozen=True)
class VehicleProfile:
    """Konfiguracja architektury modułowej dla dowolnego pojazdu szynowego."""

    profile_id: str
    display_name: str
    vehicle_id: str
    supply_label: str
    num_nodes: int
    node_distance_m: float
    v_max_kmh: float
    f_pwm_min_hz: float
    f_pwm_max_hz: float
    pwm_knee_kmh: float
    tcms_bus: str
    sw_version: str
    baseline_version: str
    urban_rf_floor: float
    tunnel_prob: float
    hardware_target: EdgeHardwareTarget
    features_mb_per_day_per_node: float = 14.0
    event_dump_mb: float = 1.6


VEHICLE_PROFILES: dict[str, VehicleProfile] = {
    "tramwaj": VehicleProfile(
        profile_id="tramwaj",
        display_name="Tramwaj niskopodłogowy (1 węzeł)",
        vehicle_id="TRAM-LF-07",
        supply_label="600/750 V DC",
        num_nodes=1,
        node_distance_m=0.0,
        v_max_kmh=70.0,
        f_pwm_min_hz=2_000.0,
        f_pwm_max_hz=5_000.0,
        pwm_knee_kmh=32.0,
        tcms_bus="CAN / Ethernet (RO, odcięty TX)",
        sw_version="TRAM-SW-2.4.0",
        baseline_version="v1.1-TRAM-FROZEN",
        urban_rf_floor=0.011,
        tunnel_prob=0.10,
        hardware_target=EdgeHardwareTarget(
            edge_platform="Syslogic RML A4NX (NVIDIA Jetson Orin NX, EN 50155, EN 50121-3-2, EN 45545-2 HL3, 16.8-137.5 V DC / opcjonalnie CPU ARM w serii)",
            node_frontend="W1 IP67 FPGA/SoC (CH1–CH2 Tekbox TBCP2 + CH3–CH4 pasywne sondy pola H @ 2 MS/s)",
            deployment_note="Pilotaż: rdzeń L1 na CPU (watchdog) + opcjonalny worker GPU Etapu II na zrzutach 1.6 MB",
        ),
    ),
    "metro": VehicleProfile(
        profile_id="metro",
        display_name="Metro tunelowe (2 węzły, trzecia szyna)",
        vehicle_id="METRO-6W-19",
        supply_label="750 V DC (3. szyna)",
        num_nodes=2,
        node_distance_m=36.0,
        v_max_kmh=90.0,
        f_pwm_min_hz=1_500.0,
        f_pwm_max_hz=3_600.0,
        pwm_knee_kmh=42.0,
        tcms_bus="MVB / TRDP (RO, PTP/PPS bez GPS)",
        sw_version="METRO-SW-3.1.2",
        baseline_version="v2.0-METRO-FROZEN",
        urban_rf_floor=0.008,
        tunnel_prob=0.85,
        hardware_target=EdgeHardwareTarget(
            edge_platform="Syslogic RML A4NX (NVIDIA Jetson Orin NX, EN 50155, EN 50121-3-2, IEC 61373, EN 45545-2 HL3, 16.8-137.5 V DC, M12, fanless, Szafa NN)",
            node_frontend="W1/W2 IP67 FPGA/SoC (CH1–CH2 Tekbox TBCP2 + CH3–CH4 pasywne sondy pola H @ 2 MS/s)",
            deployment_note="Pilotaż: rdzeń L1 na CPU (watchdog) + opcjonalny worker GPU Etapu II na zrzutach 1.6 MB",
        ),
    ),
    "ezt_3czl": VehicleProfile(
        profile_id="ezt_3czl",
        display_name="EZT 3-członowy (2 węzły, 3 kV DC)",
        vehicle_id="EZT-3CZL-014",
        supply_label="3 kV DC",
        num_nodes=2,
        node_distance_m=42.0,
        v_max_kmh=160.0,
        f_pwm_min_hz=1_200.0,
        f_pwm_max_hz=3_200.0,
        pwm_knee_kmh=68.0,
        tcms_bus="MVB / WTB / TRDP (RO, odcięty TX)",
        sw_version="EZT-SW-4.2.1",
        baseline_version="v1.3-EZT-FROZEN",
        urban_rf_floor=0.006,
        tunnel_prob=0.18,
        hardware_target=EdgeHardwareTarget(
            edge_platform="Syslogic RML A4NX (NVIDIA Jetson Orin NX, EN 50155, EN 50121-3-2, IEC 61373, EN 45545-2 HL3, 16.8-137.5 V DC, M12, fanless, Szafa NN)",
            node_frontend="W1/W2 IP67 FPGA/SoC (CH1–CH2 Tekbox TBCP2 + CH3–CH4 pasywne sondy pola H @ 2 MS/s)",
            deployment_note="Pilotaż: rdzeń L1 na CPU (watchdog) + opcjonalny worker GPU Etapu II na zrzutach 1.6 MB",
        ),
    ),
}


@dataclass(frozen=True)
class TcmsContext:
    """Ciągły wektor kontekstu eksploatacyjnego odczytany pasywnie z TCMS."""

    speed_kmh: float
    load_norm: float      # [-0.8, 1.0]: ujemne = hamowanie rekuperacyjne
    f_pwm_hz: float
    hvac_load: float      # [0.0, 1.0]
    in_tunnel: int        # 0 lub 1
    sw_version: str

    def to_feature_vector(self, profile: VehicleProfile) -> np.ndarray:
        pwm_span = max(1.0, profile.f_pwm_max_hz - profile.f_pwm_min_hz)
        return np.array(
            [
                self.speed_kmh / profile.v_max_kmh,
                self.load_norm,
                (self.f_pwm_hz - profile.f_pwm_min_hz) / pwm_span,
                self.hvac_load,
                float(self.in_tunnel),
            ],
            dtype=float,
        )


def sample_tcms_context(
    rng: np.random.Generator,
    profile: VehicleProfile,
    force_tunnel: int | None = None,
    sw_override: str | None = None,
) -> TcmsContext:
    """Losuje ciągły, fizycznie spójny punkt pracy pojazdu."""
    regime = rng.choice(["idle", "accel", "cruise", "regen"], p=[0.12, 0.33, 0.35, 0.20])
    if regime == "idle":
        speed = float(rng.uniform(0.0, 3.0))
        load = float(rng.uniform(0.02, 0.15))
    elif regime == "accel":
        speed = float(rng.uniform(5.0, profile.v_max_kmh * 0.78))
        load = float(rng.uniform(0.35, 1.0))
    elif regime == "cruise":
        speed = float(rng.uniform(profile.v_max_kmh * 0.45, profile.v_max_kmh))
        load = float(rng.uniform(0.20, 0.70))
    else:
        speed = float(rng.uniform(12.0, profile.v_max_kmh * 0.90))
        load = float(rng.uniform(-0.80, -0.20))

    speed_ratio = speed / profile.v_max_kmh
    # Nieliniowa strategia przełączania PWM (skok powyżej prędkości przejścia)
    pwm_base = profile.f_pwm_min_hz + 0.55 * (profile.f_pwm_max_hz - profile.f_pwm_min_hz) * speed_ratio
    if speed > profile.pwm_knee_kmh:
        pwm_base += 0.32 * (profile.f_pwm_max_hz - profile.f_pwm_min_hz)
    f_pwm = float(np.clip(pwm_base + rng.normal(0.0, 40.0), profile.f_pwm_min_hz, profile.f_pwm_max_hz))

    hvac = float(rng.uniform(0.10, 1.0))
    in_tunnel = int(rng.random() < profile.tunnel_prob) if force_tunnel is None else int(force_tunnel)
    sw_ver = profile.sw_version if sw_override is None else sw_override

    return TcmsContext(
        speed_kmh=speed,
        load_norm=load,
        f_pwm_hz=f_pwm,
        hvac_load=hvac,
        in_tunnel=in_tunnel,
        sw_version=sw_ver,
    )


# =============================================================================
# 2. GENERATOR SYGNAŁÓW CZASOWYCH (W1 + OPCJONALNIE W2) I PIPELINE DSP EDGE
# =============================================================================
def simulate_node_signals(
    rng: np.random.Generator,
    profile: VehicleProfile,
    tcms: TcmsContext,
    node_id: str = "W1",
    mode: str = "normal",
    severity: float = 1.0,
) -> np.ndarray:
    """Generuje 4-kanałowe okno czasowe dla węzła W1 lub W2:
    CH1 (HFCT pigtail ekranu), CH2 (bonding), CH3 (pasywna sonda pola H), CH4 (odniesienie APS).
    """
    fs = DSP_CONFIG["fs_hz"]
    n = DSP_CONFIG["n_fft"]
    t = np.arange(n) / fs

    abs_load = abs(tcms.load_norm)
    is_regen = 1.0 if tcms.load_norm < -0.05 else 0.0
    v_norm = tcms.speed_kmh / profile.v_max_kmh
    pwm_norm = (tcms.f_pwm_hz - profile.f_pwm_min_hz) / max(1.0, profile.f_pwm_max_hz - profile.f_pwm_min_hz)
    knee_step = 1.0 if tcms.speed_kmh > profile.pwm_knee_kmh else 0.0

    # Szum własny torów + miejskie tło RF (większe w tramwaju, mniejsze na linii)
    ch1 = rng.normal(0.0, 0.0042, n)
    ch2 = rng.normal(0.0, 0.0038, n)
    ch3 = rng.normal(0.0, 0.0038, n)
    ch4 = rng.normal(0.0, 0.0035 + 0.35 * profile.urban_rf_floor, n)

    ph = rng.uniform(0.0, 2.0 * np.pi, 5)
    # Nieliniowa zależność normalnej sygnatury EMC od ciągłego wektora TCMS
    amp_b1 = 0.010 + 0.042 * (abs_load ** 1.35) + 0.012 * is_regen
    amp_b2 = 0.007 + 0.032 * (0.55 * abs_load + 0.45 * pwm_norm) + 0.010 * knee_step
    amp_b3 = 0.004 + 0.018 * (0.4 * v_norm + 0.6 * (abs_load ** 1.2)) + 0.008 * knee_step + 0.004 * tcms.in_tunnel
    amp_b4 = 0.002 + 0.010 * (0.5 * abs_load + 0.5 * pwm_norm) + 0.005 * knee_step

    # Niewielka asymetria między W1 (TC1) i W2 (TC2) w pojeździe 2-węzłowym
    node_gain = 1.0 if node_id == "W1" else 0.94

    f_harm = np.clip(14.0 * tcms.f_pwm_hz, 12_000.0, 48_000.0)
    drive = (
        amp_b1 * np.sin(2.0 * np.pi * f_harm * t + ph[0])
        + amp_b2 * np.sin(2.0 * np.pi * (82_000.0 + 18_000.0 * pwm_norm) * t + ph[1])
        + amp_b3 * np.sin(2.0 * np.pi * (225_000.0 + 35_000.0 * v_norm) * t + ph[2])
        + amp_b4 * np.sin(2.0 * np.pi * 515_000.0 * t + ph[3])
    )
    hvac_sig = (0.008 + 0.022 * tcms.hvac_load) * np.sin(2.0 * np.pi * 36_000.0 * t + ph[4])
    tunnel_refl = 0.006 * tcms.in_tunnel * np.sin(2.0 * np.pi * 195_000.0 * t + ph[2])

    ch1 += node_gain * (1.00 * drive + 0.35 * hvac_sig + 0.40 * tunnel_refl)
    ch2 += node_gain * (0.64 * drive + 0.55 * hvac_sig + 0.30 * tunnel_refl)
    ch3 += node_gain * (0.52 * drive + 0.30 * hvac_sig + 0.65 * tunnel_refl)
    ch4 += 0.06 * drive + 0.70 * hvac_sig + (0.009 * tcms.in_tunnel) * np.sin(2.0 * np.pi * 330_000.0 * t + ph[1])

    # Wstrzykiwanie scenariuszy S03-S10
    if mode == "filter_degrad" and node_id == "W1":
        # S03/S08: wzrost prądu CM na pigtailu CH1 i polu CH3 w paśmie 150-650 kHz
        cm_fault = severity * (
            0.050 * np.sin(2.0 * np.pi * 265_000.0 * t + rng.uniform(0, 2 * np.pi))
            + 0.044 * np.sin(2.0 * np.pi * 520_000.0 * t + rng.uniform(0, 2 * np.pi))
            + rng.normal(0.0, 0.012, n)
        )
        ch1 += 1.15 * cm_fault
        ch2 += 0.45 * cm_fault
        ch3 += 0.85 * cm_fault
        ch4 += 0.04 * cm_fault

    elif mode == "bonding_degrad" and node_id == "W1":
        # S04 (widoczne): degradacja taśmy bondingu -> skok CH2 i nieszczelność CH3
        bond_fault = severity * (
            0.048 * np.sin(2.0 * np.pi * 115_000.0 * t + rng.uniform(0, 2 * np.pi))
            + 0.040 * np.sin(2.0 * np.pi * 340_000.0 * t + rng.uniform(0, 2 * np.pi))
            + rng.normal(0.0, 0.010, n)
        )
        ch2 += 1.25 * bond_fault
        ch3 += 0.90 * bond_fault
        ch1 += 0.30 * bond_fault

    elif mode == "wrong_side_shield":
        # S04 (niewykrywalne): uszkodzenie ekranu po drugiej stronie kabla / wózka.
        # Fizycznie lokalny czujnik po przeciwnej stronie nie widzi zmiany pola/prądu.
        pass

    elif mode == "external_rf":
        # S05: obcy nadajnik / inny pociąg (dominuje na CH4 oraz w obu węzłach W1/W2)
        ext_rf = 0.13 * np.sin(2.0 * np.pi * 310_000.0 * t + rng.uniform(0, 2 * np.pi))
        ext_rf += 0.04 * np.sin(2.0 * np.pi * 620_000.0 * t + rng.uniform(0, 2 * np.pi))
        ch4 += 1.00 * ext_rf
        ch3 += 0.40 * ext_rf
        ch1 += 0.28 * ext_rf
        ch2 += 0.22 * ext_rf

    elif mode == "tunnel_shift":
        # S06: zmiana odbić w tunelu / infrastrukturze (równoległa zmiana na CH4 i W1/W2)
        env = 0.055 * np.sin(2.0 * np.pi * 290_000.0 * t + rng.uniform(0, 2 * np.pi))
        env += 0.032 * np.sin(2.0 * np.pi * 460_000.0 * t + rng.uniform(0, 2 * np.pi))
        ch4 += 0.95 * env
        ch3 += 0.65 * env
        ch1 += 0.45 * env
        ch2 += 0.40 * env

    elif mode == "sensor_clip_ch2" and node_id == "W1":
        # S07: nasycenie ADC na CH2 od silnego prądu niskoczęstotliwościowego na taśmie bondingu
        ch2 = 1.4 * ch2 + 0.98 * np.sin(2.0 * np.pi * 1_500.0 * t) + 0.32

    elif mode == "sensor_dead_ch1" and node_id == "W1":
        # S07: przerwa toru pomiarowego CH1 (sygnał poniżej progu szumu własnego)
        ch1 = rng.normal(0.0, 0.00025, n)

    elif mode == "sensor_stuck_no_tcms_corr" and node_id == "W1":
        # S07: zawieszony czujnik CH1 — poprawny RMS i brak nasycenia, ale brak korelacji z TCMS
        ch1 = rng.normal(0.0, 0.024, n) + 0.014 * np.sin(2.0 * np.pi * 65_000.0 * t)

    elif mode == "out_of_band_hf":
        # S10: emisja 4.5 MHz (> 800 kHz). Sprzętowy filtr antyaliasingowy przed ADC (f_c = 800 kHz)
        # tłumi sygnał poniżej poziomu kwantyzacji, więc dla ADC 2 MS/s jest niewidoczna.
        pass

    signals = np.vstack([ch1, ch2, ch3, ch4])
    return np.clip(signals, -DSP_CONFIG["adc_full_scale"], DSP_CONFIG["adc_full_scale"])


def compute_psd(signal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Okno Hanna + rFFT -> jednostronne PSD."""
    fs = DSP_CONFIG["fs_hz"]
    n = DSP_CONFIG["n_fft"]
    win = hann(n, sym=False)
    win_norm = float(np.sum(win ** 2))
    freqs = rfftfreq(n, d=1.0 / fs)
    xw = (signal - np.mean(signal)) * win
    psd = (np.abs(rfft(xw)) ** 2) / (fs * win_norm)
    return freqs, psd


def extract_node_features(signals: np.ndarray) -> dict:
    """Pipeline DSP Edge: PSD -> 4 podpasma x 4 kanały + sanity + crest factor."""
    band_energies_db = np.zeros((4, len(DSP_CONFIG["bands_khz"])), dtype=float)
    rms = np.sqrt(np.mean(signals ** 2, axis=1))
    clip_ratio = np.mean(np.abs(signals) >= 0.98 * DSP_CONFIG["adc_full_scale"], axis=1)
    crest_factor = np.max(np.abs(signals), axis=1) / np.maximum(rms, 1e-12)

    for ch in range(4):
        freqs, psd = compute_psd(signals[ch])
        df = freqs[1] - freqs[0]
        for b_idx, (_, (f_lo, f_hi)) in enumerate(DSP_CONFIG["bands_khz"].items()):
            mask = (freqs >= f_lo) & (freqs < f_hi)
            energy = float(np.sum(psd[mask]) * df)
            band_energies_db[ch, b_idx] = 10.0 * np.log10(max(energy, 1e-14))

    return {
        "emc_vec": band_energies_db[:3, :].ravel(),   # 12 cech (CH1-CH3 x B1-B4)
        "band_energies_db": band_energies_db,          # (4, 4)
        "ch1_hf_db": float(np.mean(band_energies_db[0, 2:])),
        "ch4_hf_db": float(np.mean(band_energies_db[3, 2:])),
        "rms": rms,
        "clip_ratio": clip_ratio,
        "crest_factor": crest_factor,
    }


def simulate_vehicle_step(
    rng: np.random.Generator,
    profile: VehicleProfile,
    mode: str = "normal",
    severity: float = 1.0,
) -> tuple[TcmsContext, dict, dict | None]:
    """Symuluje jedno zsynchronizowane okno pojazdu (W1 oraz opcjonalnie W2 wg PTP)."""
    force_tunnel = 1 if mode == "tunnel_shift" else None
    sw_override = f"{profile.sw_version}-NEXT" if mode == "sw_update" else None
    tcms = sample_tcms_context(rng, profile, force_tunnel=force_tunnel, sw_override=sw_override)

    sig_w1 = simulate_node_signals(rng, profile, tcms, node_id="W1", mode=mode, severity=severity)
    ext_w1 = extract_node_features(sig_w1)

    ext_w2 = None
    if profile.num_nodes >= 2:
        sig_w2 = simulate_node_signals(rng, profile, tcms, node_id="W2", mode=mode, severity=severity)
        ext_w2 = extract_node_features(sig_w2)

    return tcms, ext_w1, ext_w2


# =============================================================================
# 3. WSPÓLNA BRAMKA FIZYCZNA + BUFOR KOŁOWY RAM
# =============================================================================
class EventRingBuffer:
    """Symuluje lokalny bufor kołowy RAM (zapis trwały 1.6 MB tylko przy zdarzeniu)."""

    def __init__(self, profile: VehicleProfile, capacity_windows: int = 10) -> None:
        self.profile = profile
        self.buffer: deque[dict] = deque(maxlen=capacity_windows)
        self.events_dumped = 0

    def push(self, status: str, tcms: TcmsContext, score_ratio: float) -> None:
        self.buffer.append(
            {
                "speed_kmh": round(tcms.speed_kmh, 1),
                "load_norm": round(tcms.load_norm, 2),
                "score_ratio": round(score_ratio, 2),
            }
        )
        if status == STATUS_ANOMALY:
            self.events_dumped += 1

    def data_budget_summary(self, simulated_days: float = 1.0) -> dict:
        raw_gb_per_h = 57.6 * self.profile.num_nodes
        feat_mb_day = self.profile.features_mb_per_day_per_node * self.profile.num_nodes
        dumps_mb = round(self.events_dumped * self.profile.event_dump_mb, 2)
        return {
            "raw_stream_gb_per_h": round(raw_gb_per_h, 1),
            "features_archived_mb_per_day": round(feat_mb_day, 1),
            "event_dumps_count": self.events_dumped,
            "event_dumps_mb": dumps_mb,
            "total_saved_mb_per_day": round(feat_mb_day + dumps_mb / max(1.0, simulated_days), 2),
        }


class TcmsCorrelationWatchdog:
    """Kontrola S07: wykrywa zawieszony czujnik CH1 (poprawny RMS, ale brak korelacji z TCMS)."""

    def __init__(self, window_size: int = 20, min_load_std: float = 0.16, min_corr: float = 0.25) -> None:
        self.window_size = window_size
        self.min_load_std = min_load_std
        self.min_corr = min_corr
        self._loads: deque[float] = deque(maxlen=window_size)
        self._ch1_lf_db: deque[float] = deque(maxlen=window_size)

    def reset(self) -> None:
        self._loads.clear()
        self._ch1_lf_db.clear()

    def update_and_check(self, tcms: TcmsContext, ext_w1: dict) -> bool:
        """Zwraca True jeśli korelacja z TCMS jest OK (lub okno jeszcze niepełne/stałe obciążenie)."""
        self._loads.append(abs(float(tcms.load_norm)))
        ch1_lf_db = float(np.mean(ext_w1["band_energies_db"][0, 0:2]))
        self._ch1_lf_db.append(ch1_lf_db)

        if len(self._loads) < self.window_size:
            return True

        loads_arr = np.asarray(self._loads, dtype=float)
        sig_arr = np.asarray(self._ch1_lf_db, dtype=float)
        if np.std(loads_arr) < self.min_load_std:
            return True
        if np.std(sig_arr) < 1e-6:
            return False

        corr = float(np.corrcoef(loads_arr, sig_arr)[0, 1])
        if np.isnan(corr) or corr < self.min_corr:
            return False
        return True


def check_physics_gate(
    profile: VehicleProfile,
    tcms: TcmsContext,
    ext_w1: dict,
    ext_w2: dict | None,
    ch1_expected_hf: float,
    ch4_expected_hf: float,
    w2_expected_hf: float | None,
) -> tuple[str | None, str]:
    """Wspólna bramka jakości i niejednoznaczności S09 -> S07 -> S05/S06."""
    # Priorytet 0: S09 (zmiana wersji SW w TCMS względem zamrożonej bazy)
    if tcms.sw_version != profile.sw_version:
        return STATUS_AMBIGUOUS, "S09_SW_VERSION_MISMATCH"

    # Priorytet 1: S07 (sanity checks CH1-CH3: nasycenie LF lub przerwa toru)
    if np.any(ext_w1["clip_ratio"][:3] > DSP_CONFIG["clip_ratio_limit"]) or np.any(
        ext_w1["rms"][:3] < DSP_CONFIG["rms_min_limit"]
    ):
        return STATUS_FAULT, "S07_SANITY_FAIL"

    # Priorytet 2: S05/S06 (dominacja CH4 lub zgodny skok w obu węzłach W1 i W2 wg PTP)
    ch1_delta = ext_w1["ch1_hf_db"] - ch1_expected_hf
    ch4_delta = ext_w1["ch4_hf_db"] - ch4_expected_hf
    if ch4_delta > DSP_CONFIG["ext_ch4_delta_db"] and (ch4_delta - ch1_delta) > DSP_CONFIG["ext_ch4_dom_db"]:
        return STATUS_AMBIGUOUS, "S05_EXTERNAL_CH4_DOMINANCE"

    if ext_w2 is not None and w2_expected_hf is not None:
        w2_delta = ext_w2["ch1_hf_db"] - w2_expected_hf
        if (
            w2_delta > DSP_CONFIG["w2_sync_delta_db"]
            and ch1_delta > DSP_CONFIG["w2_sync_delta_db"]
            and abs(ch1_delta - w2_delta) < DSP_CONFIG["w2_sync_diff_db"]
        ):
            return STATUS_AMBIGUOUS, "S05_S06_W1_W2_COMMON_MODE"

    return None, "VALID_SIGNAL"


# =============================================================================
# 4. TRZY DETEKTORY UCZONE WYŁĄCZNIE NA ZDROWYCH DANYCH
# =============================================================================
class KMeansMahalanobisCusumDetector:
    """Baza A: automatyczne klastry TCMS (KMeans) + Mahalanobis + zamrożony CUSUM."""

    name = "KMeans + Mahalanobis + CUSUM (Baza)"

    def __init__(self, profile: VehicleProfile, n_clusters: int = 6) -> None:
        self.profile = profile
        self.n_clusters = n_clusters
        self.tcms_scaler = StandardScaler()
        self.kmeans = KMeans(n_clusters=n_clusters, n_init=10, random_state=DSP_CONFIG["seed"])
        self.cluster_models: dict[int, dict] = {}
        self.tau_point = 8.0
        self.cusum_k = 1.0
        self.cusum_h = 8.0
        self.cusum_state = 0.0
        self.val_ch1_hf_rmse_db = 0.0

    def reset_state(self) -> None:
        self.cusum_state = 0.0

    def fit(self, x_tcms_tr: np.ndarray, y_emc_tr: np.ndarray, ch4_tr: np.ndarray, w2_tr: np.ndarray | None,
            x_tcms_val: np.ndarray, y_emc_val: np.ndarray) -> None:
        x_scaled = self.tcms_scaler.fit_transform(x_tcms_tr)
        labels = self.kmeans.fit_predict(x_scaled)

        for cid in range(self.n_clusters):
            mask = labels == cid
            sub_y = y_emc_tr[mask]
            mean = np.mean(sub_y, axis=0)
            cov = np.cov(sub_y, rowvar=False) + DSP_CONFIG["ridge_alpha"] * np.eye(sub_y.shape[1])
            self.cluster_models[cid] = {
                "mean": mean,
                "inv_cov": np.linalg.inv(cov),
                "ch1_hf_mean": float(np.mean(sub_y[:, 2:4])),
                "ch4_hf_mean": float(np.mean(ch4_tr[mask])),
                "w2_hf_mean": float(np.mean(w2_tr[mask])) if w2_tr is not None else None,
            }

        # Uczciwa kalibracja progów na wydzielonym zbiorze walidacyjnym
        val_labels = self.kmeans.predict(self.tcms_scaler.transform(x_tcms_val))
        dm_vals, res_hf_vals = [], []
        for i, cid in enumerate(val_labels):
            m = self.cluster_models[int(cid)]
            diff = y_emc_val[i] - m["mean"]
            dm_vals.append(float(np.sqrt(diff.T @ m["inv_cov"] @ diff)))
            res_hf_vals.append(float(np.mean(y_emc_val[i, 2:4]) - m["ch1_hf_mean"]))

        res_arr = np.array(res_hf_vals)
        self.val_ch1_hf_rmse_db = float(np.sqrt(np.mean(res_arr ** 2)))
        self.tau_point = float(np.percentile(dm_vals, 99.0) * 1.38)
        sigma = max(0.7, float(np.std(res_arr)))
        self.cusum_k = 1.6 * sigma
        self.cusum_h = 16.0 * sigma

    def predict_step(self, tcms: TcmsContext, ext_w1: dict, ext_w2: dict | None) -> dict:
        x_t = self.tcms_scaler.transform(tcms.to_feature_vector(self.profile).reshape(1, -1))
        cid = int(self.kmeans.predict(x_t)[0])
        m = self.cluster_models[cid]

        gate_status, gate_reason = check_physics_gate(
            self.profile, tcms, ext_w1, ext_w2, m["ch1_hf_mean"], m["ch4_hf_mean"], m["w2_hf_mean"]
        )
        diff = ext_w1["emc_vec"] - m["mean"]
        dm = float(np.sqrt(diff.T @ m["inv_cov"] @ diff))
        res_hf = float(ext_w1["ch1_hf_db"] - m["ch1_hf_mean"])

        if gate_status is not None:
            return {
                "status": gate_status,
                "reason": gate_reason,
                "score_ratio": max(dm / self.tau_point, self.cusum_state / self.cusum_h),
                "dm": dm,
                "cusum": self.cusum_state,
                "residuals_db": diff,
            }

        self.cusum_state = max(0.0, self.cusum_state + (res_hf - self.cusum_k))
        ratio = max(dm / self.tau_point, self.cusum_state / self.cusum_h)
        status = STATUS_ANOMALY if ratio >= 1.0 else STATUS_OK
        return {
            "status": status,
            "reason": "L1_THRESHOLD" if status == STATUS_ANOMALY else "NORMAL",
            "score_ratio": ratio,
            "dm": dm,
            "cusum": self.cusum_state,
            "residuals_db": diff,
        }


class IsolationForestDetector:
    """Model B (ML #1): Isolation Forest na [cechy EMC + TCMS] (punktowy, bez CUSUM)."""

    name = "Isolation Forest (ML punktowy)"

    def __init__(self, profile: VehicleProfile) -> None:
        self.profile = profile
        self.scaler = StandardScaler()
        self.iforest = IsolationForest(
            n_estimators=100,
            contamination=0.01,
            random_state=DSP_CONFIG["seed"],
        )
        self.ch1_global_mean = 0.0
        self.ch4_global_mean = 0.0
        self.w2_global_mean: float | None = None
        self.tau_score = 0.2

    def reset_state(self) -> None:
        pass

    def fit(self, x_tcms_tr: np.ndarray, y_emc_tr: np.ndarray, ch4_tr: np.ndarray, w2_tr: np.ndarray | None,
            x_tcms_val: np.ndarray, y_emc_val: np.ndarray) -> None:
        joint_tr = np.hstack([y_emc_tr, x_tcms_tr])
        self.iforest.fit(self.scaler.fit_transform(joint_tr))
        self.ch1_global_mean = float(np.mean(y_emc_tr[:, 2:4]))
        self.ch4_global_mean = float(np.mean(ch4_tr))
        self.w2_global_mean = float(np.mean(w2_tr)) if w2_tr is not None else None

        joint_val = np.hstack([y_emc_val, x_tcms_val])
        val_scores = -self.iforest.decision_function(self.scaler.transform(joint_val))
        # Przesunięcie na dodatnią skalę >= 0.05 dla czytelnego ratio
        self.score_offset = float(max(0.0, -np.min(val_scores)) + 0.05)
        self.tau_score = float(np.percentile(val_scores + self.score_offset, 99.0) * 1.25)

    def predict_step(self, tcms: TcmsContext, ext_w1: dict, ext_w2: dict | None) -> dict:
        gate_status, gate_reason = check_physics_gate(
            self.profile, tcms, ext_w1, ext_w2, self.ch1_global_mean, self.ch4_global_mean, self.w2_global_mean
        )
        joint = np.hstack([ext_w1["emc_vec"], tcms.to_feature_vector(self.profile)]).reshape(1, -1)
        raw_score = float(-self.iforest.decision_function(self.scaler.transform(joint))[0] + self.score_offset)
        ratio = raw_score / self.tau_score

        if gate_status is not None:
            return {"status": gate_status, "reason": gate_reason, "score_ratio": ratio, "cusum": 0.0}

        status = STATUS_ANOMALY if ratio >= 1.0 else STATUS_OK
        return {
            "status": status,
            "reason": "IFOREST_SCORE" if status == STATUS_ANOMALY else "NORMAL",
            "score_ratio": ratio,
            "cusum": 0.0,
        }


class MlpResidualCusumDetector:
    """Model C (ML #2): Sieć MLP uczy się ciągłej mapy TCMS -> zdrowe widmo EMC + zamrożony CUSUM."""

    name = "MLP (TCMS->EMC) + CUSUM (Hybryda)"

    def __init__(self, profile: VehicleProfile) -> None:
        self.profile = profile
        self.x_scaler = StandardScaler()
        self.y_scaler = StandardScaler()
        self.mlp = MLPRegressor(
            hidden_layer_sizes=(24, 12),
            activation="relu",
            solver="lbfgs",
            alpha=0.05,
            max_iter=600,
            random_state=DSP_CONFIG["seed"],
        )
        self.ch4_mlp = MLPRegressor(
            hidden_layer_sizes=(12, 6),
            activation="relu",
            solver="lbfgs",
            alpha=0.05,
            max_iter=400,
            random_state=DSP_CONFIG["seed"],
        )
        self.w2_mlp: MLPRegressor | None = None
        self.res_std = np.ones(12)
        self.tau_point = 3.5
        self.cusum_k = 0.8
        self.cusum_h = 6.0
        self.cusum_state = 0.0
        self.point_streak = 0
        self.val_ch1_hf_rmse_db = 0.0
        self.tcms_watchdog = TcmsCorrelationWatchdog()

    def reset_state(self) -> None:
        self.cusum_state = 0.0
        self.point_streak = 0
        self.tcms_watchdog.reset()

    def fit(self, x_tcms_tr: np.ndarray, y_emc_tr: np.ndarray, ch4_tr: np.ndarray, w2_tr: np.ndarray | None,
            x_tcms_val: np.ndarray, y_emc_val: np.ndarray) -> None:
        xs_tr = self.x_scaler.fit_transform(x_tcms_tr)
        ys_tr = self.y_scaler.fit_transform(y_emc_tr)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=ConvergenceWarning)
            self.mlp.fit(xs_tr, ys_tr)
            self.ch4_mlp.fit(xs_tr, ch4_tr)
            if w2_tr is not None:
                self.w2_mlp = MLPRegressor(
                    hidden_layer_sizes=(12, 6),
                    activation="relu",
                    solver="lbfgs",
                    alpha=0.05,
                    max_iter=400,
                    random_state=DSP_CONFIG["seed"],
                )
                self.w2_mlp.fit(xs_tr, w2_tr)

        xs_val = self.x_scaler.transform(x_tcms_val)
        y_pred_val = self.y_scaler.inverse_transform(self.mlp.predict(xs_val))
        res_val = y_emc_val - y_pred_val
        self.res_std = np.maximum(np.std(res_val, axis=0), 0.35)

        d_res_val = np.sqrt(np.mean((res_val / self.res_std) ** 2, axis=1))
        res_hf_val = np.mean(res_val[:, 2:4], axis=1)

        self.val_ch1_hf_rmse_db = float(np.sqrt(np.mean(res_hf_val ** 2)))
        self.tau_point = float(np.percentile(d_res_val, 99.0) * 1.38)
        sigma = max(0.5, float(np.std(res_hf_val)))
        self.cusum_k = 1.6 * sigma
        self.cusum_h = 16.0 * sigma

    def predict_step(self, tcms: TcmsContext, ext_w1: dict, ext_w2: dict | None) -> dict:
        xs = self.x_scaler.transform(tcms.to_feature_vector(self.profile).reshape(1, -1))
        y_pred = self.y_scaler.inverse_transform(self.mlp.predict(xs))[0]
        ch4_exp = float(self.ch4_mlp.predict(xs)[0])
        w2_exp = float(self.w2_mlp.predict(xs)[0]) if self.w2_mlp is not None else None
        ch1_exp_hf = float(np.mean(y_pred[2:4]))

        gate_status, gate_reason = check_physics_gate(
            self.profile, tcms, ext_w1, ext_w2, ch1_exp_hf, ch4_exp, w2_exp
        )
        res_db = ext_w1["emc_vec"] - y_pred
        d_res = float(np.sqrt(np.mean((res_db / self.res_std) ** 2)))
        res_hf = float(ext_w1["ch1_hf_db"] - ch1_exp_hf)

        if gate_status in (STATUS_FAULT, STATUS_AMBIGUOUS) and gate_reason in (
            "S09_SW_VERSION_MISMATCH",
            "S07_SANITY_FAIL",
        ):
            return {
                "status": gate_status,
                "reason": gate_reason,
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
            }

        if not self.tcms_watchdog.update_and_check(tcms, ext_w1):
            return {
                "status": STATUS_FAULT,
                "reason": "S07_TCMS_CORRELATION_LOST",
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
            }

        if gate_status is not None:
            return {
                "status": gate_status,
                "reason": gate_reason,
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
            }

        self.cusum_state = max(0.0, self.cusum_state + (res_hf - self.cusum_k))
        self.point_streak = self.point_streak + 1 if d_res >= self.tau_point else 0
        point_confirmed = self.point_streak >= 2
        cusum_confirmed = self.cusum_state >= self.cusum_h
        ratio = max(d_res / self.tau_point, self.cusum_state / self.cusum_h)
        status = STATUS_ANOMALY if (point_confirmed or cusum_confirmed) else STATUS_OK
        return {
            "status": status,
            "reason": "MLP_CUSUM_ALARM" if status == STATUS_ANOMALY else "NORMAL",
            "score_ratio": ratio,
            "d_res": d_res,
            "cusum": self.cusum_state,
            "residuals_db": res_db,
        }


# =============================================================================
# 4B. EKSPORT WAG NA EMC-EDGE (JETSON / CPU) + LEKKI RUNTIME NUMPY (ZERO SKLEARN)
# =============================================================================
def _pack_mlp_arrays(arrays: dict[str, np.ndarray], prefix: str, mlp: MLPRegressor) -> None:
    """Zapisuje wagi i biasy warstw MLPRegressor jako tablice float32."""
    arrays[f"{prefix}_n_layers"] = np.array([len(mlp.coefs_)], dtype=np.int32)
    for idx, (w, b) in enumerate(zip(mlp.coefs_, mlp.intercepts_)):
        arrays[f"{prefix}_W{idx}"] = np.asarray(w, dtype=np.float32)
        arrays[f"{prefix}_b{idx}"] = np.asarray(b, dtype=np.float32)


def _forward_relu(x_in: np.ndarray, weights: dict[str, np.ndarray], prefix: str) -> np.ndarray:
    """Wykonuje deterministyczny forward pass MLP (ReLU w warstwach ukrytych) w czystym NumPy."""
    n_layers = int(weights[f"{prefix}_n_layers"][0])
    h = np.asarray(x_in, dtype=np.float32)
    for idx in range(n_layers):
        h = h @ weights[f"{prefix}_W{idx}"] + weights[f"{prefix}_b{idx}"]
        if idx < n_layers - 1:
            h = np.maximum(0.0, h)
    return h.astype(np.float64)


def export_mlp_edge_bundle(det: MlpResidualCusumDetector, models_dir: str) -> dict:
    """Eksportuje model MLP+CUSUM do lekkiego pliku wag .npz oraz manifestu JSON z SHA-256."""
    os.makedirs(models_dir, exist_ok=True)
    pid = det.profile.profile_id
    weights_filename = f"{pid}_l1_weights.npz"
    manifest_filename = f"{pid}_l1_manifest.json"
    weights_path = os.path.join(models_dir, weights_filename)
    manifest_path = os.path.join(models_dir, manifest_filename)

    arrays: dict[str, np.ndarray] = {
        "x_mean": np.asarray(det.x_scaler.mean_, dtype=np.float32),
        "x_scale": np.asarray(det.x_scaler.scale_, dtype=np.float32),
        "y_mean": np.asarray(det.y_scaler.mean_, dtype=np.float32),
        "y_scale": np.asarray(det.y_scaler.scale_, dtype=np.float32),
        "res_std": np.asarray(det.res_std, dtype=np.float32),
        "tau_point": np.array([det.tau_point], dtype=np.float32),
        "cusum_k": np.array([det.cusum_k], dtype=np.float32),
        "cusum_h": np.array([det.cusum_h], dtype=np.float32),
        "has_w2": np.array([1 if det.w2_mlp is not None else 0], dtype=np.int32),
    }
    _pack_mlp_arrays(arrays, "mlp", det.mlp)
    _pack_mlp_arrays(arrays, "ch4", det.ch4_mlp)
    if det.w2_mlp is not None:
        _pack_mlp_arrays(arrays, "w2", det.w2_mlp)

    np.savez(weights_path, **arrays)

    with open(weights_path, "rb") as fh:
        weights_sha256 = hashlib.sha256(fh.read()).hexdigest()
    weights_size_kb = round(os.path.getsize(weights_path) / 1024.0, 2)

    manifest = {
        "vehicle_profile": pid,
        "display_name": det.profile.display_name,
        "baseline_version": det.profile.baseline_version,
        "calibrated_tcms_sw": det.profile.sw_version,
        "edge_platform": det.profile.hardware_target.edge_platform,
        "node_frontend": det.profile.hardware_target.node_frontend,
        "deployment_note": det.profile.hardware_target.deployment_note,
        "weights_file": weights_filename,
        "weights_sha256": weights_sha256,
        "weights_size_kb": weights_size_kb,
        "dtype": "float32",
        "process_architecture": {
            "process_1_realtime_l1": "CPU watchdog (deterministyczny, zero sklearn)",
            "process_2_async_l2": "Opcjonalny worker GPU Jetson (wyzwalany tylko na zrzutach 1.6 MB, Etap II)",
        },
    }
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    manifest["manifest_path"] = manifest_path
    manifest["weights_path"] = weights_path
    return manifest


class StandaloneEdgeRuntime:
    """Produkcyjny runtime L1 dla EMC-Edge (czysty NumPy — zero zależności sklearn)."""

    def __init__(self, manifest_path: str, profile: VehicleProfile) -> None:
        self.profile = profile
        with open(manifest_path, "r", encoding="utf-8") as fh:
            self.manifest = json.load(fh)

        weights_path = os.path.join(os.path.dirname(manifest_path), self.manifest["weights_file"])
        with open(weights_path, "rb") as fh:
            actual_sha = hashlib.sha256(fh.read()).hexdigest()
        if actual_sha != self.manifest["weights_sha256"]:
            raise ValueError(
                f"Błąd integralności wag L1 ({weights_path}): "
                f"oczekiwano {self.manifest['weights_sha256']}, jest {actual_sha}"
            )
        self.sha256_verified = True
        with np.load(weights_path, allow_pickle=False) as npz:
            self._weights: dict[str, np.ndarray] = {k: npz[k] for k in npz.files}
        self.x_mean = self._weights["x_mean"].astype(np.float32)
        self.x_scale = self._weights["x_scale"].astype(np.float32)
        self.y_mean = self._weights["y_mean"].astype(np.float64)
        self.y_scale = self._weights["y_scale"].astype(np.float64)
        self.res_std = self._weights["res_std"].astype(np.float64)
        self.tau_point = float(self._weights["tau_point"][0])
        self.cusum_k = float(self._weights["cusum_k"][0])
        self.cusum_h = float(self._weights["cusum_h"][0])
        self.has_w2 = bool(int(self._weights["has_w2"][0]))
        self.cusum_state = 0.0
        self.point_streak = 0
        self.tcms_watchdog = TcmsCorrelationWatchdog()

    def reset_state(self) -> None:
        self.cusum_state = 0.0
        self.point_streak = 0
        self.tcms_watchdog.reset()

    def predict_expected_emc(self, tcms: TcmsContext) -> tuple[np.ndarray, float, float | None]:
        """Zwraca (y_pred_db, ch4_exp_db, w2_exp_db) w czystym NumPy."""
        x_raw = tcms.to_feature_vector(self.profile).astype(np.float32)
        xs = (x_raw - self.x_mean) / self.x_scale
        y_scaled = _forward_relu(xs, self._weights, "mlp")
        y_pred = y_scaled * self.y_scale + self.y_mean
        ch4_exp = float(_forward_relu(xs, self._weights, "ch4").reshape(-1)[0])
        w2_exp = float(_forward_relu(xs, self._weights, "w2").reshape(-1)[0]) if self.has_w2 else None
        return y_pred, ch4_exp, w2_exp

    def predict_step(self, tcms: TcmsContext, ext_w1: dict, ext_w2: dict | None) -> dict:
        y_pred, ch4_exp, w2_exp = self.predict_expected_emc(tcms)
        ch1_exp_hf = float(np.mean(y_pred[2:4]))

        gate_status, gate_reason = check_physics_gate(
            self.profile, tcms, ext_w1, ext_w2, ch1_exp_hf, ch4_exp, w2_exp
        )
        res_db = ext_w1["emc_vec"] - y_pred
        d_res = float(np.sqrt(np.mean((res_db / self.res_std) ** 2)))
        res_hf = float(ext_w1["ch1_hf_db"] - ch1_exp_hf)

        if gate_status in (STATUS_FAULT, STATUS_AMBIGUOUS) and gate_reason in (
            "S09_SW_VERSION_MISMATCH",
            "S07_SANITY_FAIL",
        ):
            return {
                "status": gate_status,
                "reason": gate_reason,
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
                "y_pred_db": y_pred,
            }

        if not self.tcms_watchdog.update_and_check(tcms, ext_w1):
            return {
                "status": STATUS_FAULT,
                "reason": "S07_TCMS_CORRELATION_LOST",
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
                "y_pred_db": y_pred,
            }

        if gate_status is not None:
            return {
                "status": gate_status,
                "reason": gate_reason,
                "score_ratio": max(d_res / self.tau_point, self.cusum_state / self.cusum_h),
                "d_res": d_res,
                "cusum": self.cusum_state,
                "residuals_db": res_db,
                "y_pred_db": y_pred,
            }

        self.cusum_state = max(0.0, self.cusum_state + (res_hf - self.cusum_k))
        self.point_streak = self.point_streak + 1 if d_res >= self.tau_point else 0
        point_confirmed = self.point_streak >= 2
        cusum_confirmed = self.cusum_state >= self.cusum_h
        ratio = max(d_res / self.tau_point, self.cusum_state / self.cusum_h)
        status = STATUS_ANOMALY if (point_confirmed or cusum_confirmed) else STATUS_OK
        return {
            "status": status,
            "reason": "STANDALONE_L1_ALARM" if status == STATUS_ANOMALY else "NORMAL",
            "score_ratio": ratio,
            "d_res": d_res,
            "cusum": self.cusum_state,
            "residuals_db": res_db,
            "y_pred_db": y_pred,
        }


# =============================================================================
# 5. REGUŁOWE L2 + DYNAMICZNY RAPORT UTRZYMANIOWY JSON
# =============================================================================
def infer_l2_hypothesis(residuals_db: np.ndarray) -> tuple[str, str]:
    """Prosta diagnostyka L2 z 12 rezyduów dB (CH1-CH3 x 4 podpasma)."""
    ch_means = [
        float(np.mean(residuals_db[0:4])),   # CH1 pigtail ekranu
        float(np.mean(residuals_db[4:8])),   # CH2 bonding
        float(np.mean(residuals_db[8:12])),  # CH3 pasywna sonda pola H
    ]
    ch1_hf = float(np.mean(residuals_db[2:4]))
    ch2_mid = float(np.mean(residuals_db[5:7]))

    if ch1_hf >= ch_means[1] + 1.5:
        return (
            "CH1 (HFCT pigtail ekranu TC1) + CH3 (sonda pola H)",
            "Hipoteza L2: wzrost CM w 150-800 kHz na CH1 (bez pom. tłumienia we/wy) — inspekcja filtra CM / ekranu.",
        )
    if ch2_mid > ch1_hf:
        return (
            "CH2 (taśma bondingu) + CH3 (sonda pola H)",
            "Hipoteza L2: wzrost w CH2/CH3 — podejrzenie korozji lub poluzowania połączenia wyrównawczego (bonding).",
        )
    return (
        "CH1-CH3 (wielokanałowa)",
        "Hipoteza L2: rozlana zmiana widma — wymagana weryfikacja serwisowa P1/P2.",
    )


def build_maintenance_report(
    profile: VehicleProfile,
    tcms: TcmsContext,
    ext_w1: dict,
    pred: dict,
    ring_buffer: EventRingBuffer,
    cusum_h: float,
    edge_deployment: dict,
) -> dict:
    """Generuje kompletny raport JSON z rzeczywistego wyjścia modelu hybrydowego."""
    zone, l2_hyp = infer_l2_hypothesis(pred["residuals_db"])
    return {
        "vehicle_id": profile.vehicle_id,
        "vehicle_profile": profile.display_name,
        "supply": profile.supply_label,
        "nodes_count": profile.num_nodes,
        "timestamp_utc": "2026-12-12T10:45:00Z",
        "sw_config_version": {
            "tcms_sw": tcms.sw_version,
            "baseline": profile.baseline_version,
            "model": "MLP(TCMS->EMC) + Frozen CUSUM (Standalone NumPy)",
        },
        "edge_deployment": edge_deployment,
        "tcms_state": {
            "speed_kmh": round(tcms.speed_kmh, 1),
            "load_norm": round(tcms.load_norm, 2),
            "f_pwm_hz": round(tcms.f_pwm_hz, 0),
            "hvac_load": round(tcms.hvac_load, 2),
            "in_tunnel": bool(tcms.in_tunnel),
        },
        "status": pred["status"],
        "anomaly_zone": {
            "zone_label": zone,
            "ch1_hf_residual_db": round(float(np.mean(pred["residuals_db"][2:4])), 2),
            "normalized_score_ratio": round(float(pred["score_ratio"]), 2),
            "l2_hypothesis": l2_hyp,
        },
        "data_quality": {
            "overall": "WIARYGODNE",
            "max_clip_ratio": round(float(np.max(ext_w1["clip_ratio"][:3])), 4),
            "min_rms": round(float(np.min(ext_w1["rms"][:3])), 5),
            "ch1_crest_factor": round(float(ext_w1["crest_factor"][0]), 2),
            "budget_summary": ring_buffer.data_budget_summary(),
        },
        "trend": {
            "cusum_value": round(float(pred["cusum"]), 2),
            "cusum_threshold_h": round(float(cusum_h), 2),
        },
        "recommended_action": (
            "Zaplanować inspekcję filtra CM, ekranu wiązki i taśmy bondingu "
            "podczas najbliższego planowego przeglądu P1/P2."
        ),
        "safety_disclaimer": (
            "Alarm NIE wycofuje pojazdu z ruchu i NIE dowodzi niezgodności z EN 50121 "
            "(pole bliskie != pole dalekie 10 m). DANE SYNTETYCZNE."
        ),
    }


# =============================================================================
# 6. BENCHMARK NA 3 POJAZDACH I TEST SCENARIUSZY S01-S10
# =============================================================================
def collect_healthy_dataset(
    rng: np.random.Generator, profile: VehicleProfile, n_samples: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
    x_tcms, y_emc, ch4_hf = [], [], []
    w2_hf = [] if profile.num_nodes >= 2 else None
    for _ in range(n_samples):
        tcms, ext_w1, ext_w2 = simulate_vehicle_step(rng, profile, mode="normal")
        x_tcms.append(tcms.to_feature_vector(profile))
        y_emc.append(ext_w1["emc_vec"])
        ch4_hf.append(ext_w1["ch4_hf_db"])
        if w2_hf is not None and ext_w2 is not None:
            w2_hf.append(ext_w2["ch1_hf_db"])
    return (
        np.vstack(x_tcms),
        np.vstack(y_emc),
        np.array(ch4_hf),
        np.array(w2_hf) if w2_hf is not None else None,
    )


def evaluate_profile(profile: VehicleProfile) -> dict:
    rng = np.random.default_rng(DSP_CONFIG["seed"])
    x_tr, y_tr, ch4_tr, w2_tr = collect_healthy_dataset(rng, profile, DSP_CONFIG["train_windows"])
    x_val, y_val, _, _ = collect_healthy_dataset(rng, profile, DSP_CONFIG["val_windows"])

    det_kmeans = KMeansMahalanobisCusumDetector(profile)
    det_iforest = IsolationForestDetector(profile)
    det_mlp = MlpResidualCusumDetector(profile)

    det_kmeans.fit(x_tr, y_tr, ch4_tr, w2_tr, x_val, y_val)
    det_iforest.fit(x_tr, y_tr, ch4_tr, w2_tr, x_val, y_val)
    det_mlp.fit(x_tr, y_tr, ch4_tr, w2_tr, x_val, y_val)

    detectors = [det_kmeans, det_iforest, det_mlp]

    # Eksport lekkich wag .npz + manifestu SHA-256 pod EMC-Edge (Jetson / CPU)
    models_dir = os.path.join(DSP_CONFIG["output_dir"], "edge_models")
    manifest = export_mlp_edge_bundle(det_mlp, models_dir)
    runtime = StandaloneEdgeRuntime(manifest["manifest_path"], profile)

    # Pomiar czasu inferencji (100 okien) i rozmiaru modelu na Edge
    bench_steps = [simulate_vehicle_step(rng, profile, mode="normal") for _ in range(100)]
    edge_metrics = {}
    for det in detectors:
        det.reset_state()
        t0 = time.perf_counter()
        for tcms, ext_w1, ext_w2 in bench_steps:
            det.predict_step(tcms, ext_w1, ext_w2)
        elapsed_ms = ((time.perf_counter() - t0) / len(bench_steps)) * 1000.0
        size_kb = len(pickle.dumps(det)) / 1024.0
        edge_metrics[det.name] = {
            "infer_ms": round(elapsed_ms, 3),
            "size_kb": round(size_kb, 1),
            "val_ch1_hf_rmse_db": round(getattr(det, "val_ch1_hf_rmse_db", float("nan")), 2),
        }

    # Weryfikacja numeryczna StandaloneEdgeRuntime (NumPy float32) vs sklearn na 50 oknach
    verify_steps = bench_steps[:50]
    det_mlp.reset_state()
    runtime.reset_state()
    max_diff_db = 0.0
    t0_rt = time.perf_counter()
    for tcms, ext_w1, ext_w2 in verify_steps:
        r_rt = runtime.predict_step(tcms, ext_w1, ext_w2)
    standalone_infer_ms = ((time.perf_counter() - t0_rt) / len(verify_steps)) * 1000.0

    det_mlp.reset_state()
    runtime.reset_state()
    for tcms, ext_w1, ext_w2 in verify_steps:
        r_sk = det_mlp.predict_step(tcms, ext_w1, ext_w2)
        r_rt = runtime.predict_step(tcms, ext_w1, ext_w2)
        diff_db = float(np.max(np.abs(r_sk["residuals_db"] - r_rt["residuals_db"])))
        if diff_db > max_diff_db:
            max_diff_db = diff_db

    edge_deployment = {
        "edge_platform": profile.hardware_target.edge_platform,
        "node_frontend": profile.hardware_target.node_frontend,
        "weights_file": manifest["weights_file"],
        "weights_sha256": manifest["weights_sha256"],
        "weights_size_kb": manifest["weights_size_kb"],
        "standalone_infer_ms": round(standalone_infer_ms, 3),
        "max_diff_vs_sklearn_db": round(max_diff_db, 6),
        "sha256_verified": runtime.sha256_verified,
    }

    # Test S01-S10 (każdy scenariusz na czystym stanie CUSUM)
    scenario_specs = [
        ("S01_S02_normal", "normal", 0.0, 60),
        ("S03_filter_degrad", "filter_degrad", 0.85, 15),
        ("S04_bonding_visible", "bonding_degrad", 0.90, 15),
        ("S04_wrong_side_UNOBS", "wrong_side_shield", 1.0, 15),
        ("S05_external_rf", "external_rf", 1.0, 15),
        ("S06_tunnel_shift", "tunnel_shift", 1.0, 15),
        ("S07_clip_ch2", "sensor_clip_ch2", 1.0, 10),
        ("S07_dead_ch1", "sensor_dead_ch1", 1.0, 10),
        ("S07_no_tcms_corr", "sensor_stuck_no_tcms_corr", 1.0, 28),
        ("S09_sw_update", "sw_update", 1.0, 10),
        ("S10_out_of_band_UNOBS", "out_of_band_hf", 1.0, 15),
    ]

    scenario_results = {det.name: {} for det in detectors}
    for sc_name, mode, sev, count in scenario_specs:
        steps = [simulate_vehicle_step(rng, profile, mode=mode, severity=sev) for _ in range(count)]
        for det in detectors:
            det.reset_state()
            counts = {STATUS_OK: 0, STATUS_ANOMALY: 0, STATUS_AMBIGUOUS: 0, STATUS_FAULT: 0}
            for tcms, ext_w1, ext_w2 in steps:
                res = det.predict_step(tcms, ext_w1, ext_w2)
                counts[res["status"]] += 1
            scenario_results[det.name][sc_name] = counts

    # Długa powolna degradacja S08 (10 zdrowych + 50 narastających 0.04 -> 0.44)
    s08_ramps = np.concatenate([np.zeros(10), np.linspace(0.04, 0.44, 50)])
    s08_steps = [
        simulate_vehicle_step(rng, profile, mode="normal" if r == 0 else "filter_degrad", severity=float(r))
        for r in s08_ramps
    ]
    s08_curves = {}
    s08_first_alarm = {}
    ring_buf = EventRingBuffer(profile)
    sample_report = None

    for det in detectors:
        det.reset_state()
        ratios = []
        first_idx = None
        for idx, (tcms, ext_w1, ext_w2) in enumerate(s08_steps):
            res = det.predict_step(tcms, ext_w1, ext_w2)
            ratios.append(res["score_ratio"])
            if det is det_mlp:
                ring_buf.push(res["status"], tcms, res["score_ratio"])
                if res["status"] == STATUS_ANOMALY and sample_report is None:
                    sample_report = build_maintenance_report(
                        profile, tcms, ext_w1, res, ring_buf, det.cusum_h, edge_deployment
                    )
            if res["status"] == STATUS_ANOMALY and first_idx is None:
                first_idx = idx
        s08_curves[det.name] = ratios
        s08_first_alarm[det.name] = first_idx

    return {
        "profile": asdict(profile),
        "edge_deployment": edge_deployment,
        "edge_metrics": edge_metrics,
        "scenario_results": scenario_results,
        "s08_curves": s08_curves,
        "s08_first_alarm": s08_first_alarm,
        "sample_report": sample_report,
        "data_budget": ring_buf.data_budget_summary(),
    }


def plot_benchmark(all_results: dict[str, dict], out_path: str) -> None:
    """Tworzy 6-panelowy wykres porównawczy: 3 pojazdy x (dynamika S08 + dokładność/Edge)."""
    plt.rcParams.update({"font.size": 9.8, "axes.edgecolor": "#CBD5E1"})
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 8.6), gridspec_kw={"height_ratios": [1.3, 1.0], "hspace": 0.34, "wspace": 0.22})

    colors = {
        "KMeans + Mahalanobis + CUSUM (Baza)": "#1D4ED8",
        "Isolation Forest (ML punktowy)": "#D97706",
        "MLP (TCMS->EMC) + CUSUM (Hybryda)": "#DC2626",
    }
    short_labels = {
        "KMeans + Mahalanobis + CUSUM (Baza)": "KMeans + Mahal. + CUSUM",
        "Isolation Forest (ML punktowy)": "Isolation Forest (punktowy)",
        "MLP (TCMS->EMC) + CUSUM (Hybryda)": "MLP (TCMS→EMC) + CUSUM",
    }

    profile_keys = ["tramwaj", "metro", "ezt_3czl"]
    steps_x = np.arange(60)

    for col, pkey in enumerate(profile_keys):
        res = all_results[pkey]
        prof = res["profile"]
        ax_top = axes[0, col]
        ax_bot = axes[1, col]

        # Wiersz 1: S08 powolna degradacja (Score / Próg)
        ax_top.axvspan(0, 10, color="#F8FAFC", alpha=0.9, zorder=0)
        ax_top.axvspan(10, 59, color="#FFF7ED", alpha=0.7, zorder=0)
        ax_top.axvline(10, color="#64748B", ls=":", lw=1.2)
        ax_top.axhline(1.0, color="#0F172A", ls="--", lw=1.4, label="Próg alarmu (ratio = 1.0)")

        for mname, curve in res["s08_curves"].items():
            alarm_k = res["s08_first_alarm"][mname]
            tag = f"krok {alarm_k}" if alarm_k is not None else "brak"
            ax_top.plot(
                steps_x,
                curve,
                color=colors[mname],
                lw=2.0,
                label=f"{short_labels[mname]} ({tag})",
            )

        ax_top.set_title(
            f"{prof['display_name']}\n({prof['supply_label']}, {prof['tcms_bus'].split('(')[0].strip()})",
            fontweight="bold",
            fontsize=10.2,
            pad=8,
        )
        ax_top.set_xlabel("Krok S08 (0-9: norma, 10-59: łagodny dryft)", fontweight="bold")
        if col == 0:
            ax_top.set_ylabel("Score / Próg alarmu [-]", fontweight="bold")
        ymax = max(2.6, float(max(max(c) for c in res["s08_curves"].values())) * 1.12)
        ax_top.set_ylim(0, ymax)
        ax_top.grid(True, ls="--", alpha=0.35)
        ax_top.legend(loc="upper left", fontsize=7.7, frameon=True, facecolor="white", framealpha=0.94)

        # Wiersz 2: Porównanie błędu normalnej bazy (RMSE) + czas/rozmiar Edge + granice S04/S10
        km_rmse = res["edge_metrics"]["KMeans + Mahalanobis + CUSUM (Baza)"]["val_ch1_hf_rmse_db"]
        mlp_rmse = res["edge_metrics"]["MLP (TCMS->EMC) + CUSUM (Hybryda)"]["val_ch1_hf_rmse_db"]
        km_ms = res["edge_metrics"]["KMeans + Mahalanobis + CUSUM (Baza)"]["infer_ms"]
        if_ms = res["edge_metrics"]["Isolation Forest (ML punktowy)"]["infer_ms"]
        rt_ms = res["edge_deployment"]["standalone_infer_ms"]
        rt_kb = res["edge_deployment"]["weights_size_kb"]

        bars = ax_bot.bar(
            ["KMeans\n(6 klastrów)", "MLP\n(ciągły TCMS)"],
            [km_rmse, mlp_rmse],
            color=["#3B82F6", "#16A34A"],
            width=0.46,
            edgecolor="#1E293B",
            lw=0.8,
        )
        for bar, val in zip(bars, [km_rmse, mlp_rmse]):
            ax_bot.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + 0.08,
                f"{val:.2f} dB",
                ha="center",
                va="bottom",
                fontweight="bold",
                fontsize=9.2,
            )

        ax_bot.set_ylim(0, max(km_rmse, mlp_rmse) * 1.56)
        if col == 0:
            ax_bot.set_ylabel("RMSE normalnej bazy CH1 [dB]", fontweight="bold")
        ax_bot.set_title("Dokładność bazy i lekki runtime EMC-Edge", fontweight="bold", fontsize=9.8)
        ax_bot.grid(True, axis="y", ls="--", alpha=0.35)

        info_txt = (
            f"Czas Edge: KMeans {km_ms:.2f} ms | IF {if_ms:.2f} ms\n"
            f"EMC-Edge NumPy (.npz): {rt_ms:.3f} ms ({rt_kb:.1f} KB, SHA-256)\n"
            f"Granice (0/15): S04 zła str. ekranu = 0 | S10 (>800 kHz) = 0"
        )
        ax_bot.text(
            0.5,
            0.96,
            info_txt,
            transform=ax_bot.transAxes,
            ha="center",
            va="top",
            fontsize=7.6,
            color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
        )

    fig.suptitle(
        "Uniwersalny silnik L1: Tramwaj vs Metro vs EZT — Baza statystyczna vs ML (ciągły TCMS)",
        fontsize=13.0,
        fontweight="bold",
        color="#0F172A",
        y=0.97,
    )
    fig.text(
        0.5,
        0.015,
        "DANE SYNTETYCZNE — porównanie zachowania algorytmów na ciągłym TCMS (nie jest miarą skuteczności eksploatacyjnej; pole bliskie ≠ pole dalekie 10 m)",
        ha="center",
        fontsize=8.8,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEE2E2", edgecolor="#FCA5A5"),
    )

    plt.subplots_adjust(top=0.88, bottom=0.10, left=0.06, right=0.98)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    all_results = {}
    for pkey, profile in VEHICLE_PROFILES.items():
        all_results[pkey] = evaluate_profile(profile)

    out_dir = DSP_CONFIG["output_dir"]
    png_path = os.path.join(out_dir, "BENCHMARK_ML_vs_Baza_3Pojazdy.png")
    json_path = os.path.join(out_dir, "benchmark_results.json")

    plot_benchmark(all_results, png_path)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(all_results, fh, ensure_ascii=False, indent=2)

    print("DANE SYNTETYCZNE — Benchmark uniwersalny (Tramwaj / Metro / EZT):")
    for pkey, res in all_results.items():
        print(f"\n=== {res['profile']['display_name']} (węzły={res['profile']['num_nodes']}) ===")
        for mname, m in res["edge_metrics"].items():
            print(f"  {mname:36s} | czas={m['infer_ms']:5.3f} ms | rozmiar={m['size_kb']:5.1f} KB | RMSE_CH1={m['val_ch1_hf_rmse_db']} dB | S08_alarm_krok={res['s08_first_alarm'][mname]}")
        mlp_sc = res["scenario_results"]["MLP (TCMS->EMC) + CUSUM (Hybryda)"]
        print(
            f"  MLP+CUSUM S01/S02_FA={mlp_sc['S01_S02_normal'][STATUS_ANOMALY]}/60 | "
            f"S03={mlp_sc['S03_filter_degrad'][STATUS_ANOMALY]}/15 | "
            f"S04_vis={mlp_sc['S04_bonding_visible'][STATUS_ANOMALY]}/15 | "
            f"S04_wrong={mlp_sc['S04_wrong_side_UNOBS'][STATUS_ANOMALY]}/15 | "
            f"S05_ambig={mlp_sc['S05_external_rf'][STATUS_AMBIGUOUS]}/15 | "
            f"S06_ambig={mlp_sc['S06_tunnel_shift'][STATUS_AMBIGUOUS]}/15 | "
            f"S07_clip={mlp_sc['S07_clip_ch2'][STATUS_FAULT]}/10 | "
            f"S07_dead={mlp_sc['S07_dead_ch1'][STATUS_FAULT]}/10 | "
            f"S07_corr_lost={mlp_sc['S07_no_tcms_corr'][STATUS_FAULT]}/28 | "
            f"S09_ambig={mlp_sc['S09_sw_update'][STATUS_AMBIGUOUS]}/10 | "
            f"S10_unobs={mlp_sc['S10_out_of_band_UNOBS'][STATUS_ANOMALY]}/15"
        )
        print(f"  Budżet danych: {res['data_budget']}")
        ed = res["edge_deployment"]
        print(
            f"  Standalone NumPy Runtime: czas={ed['standalone_infer_ms']:.3f} ms | "
            f"wagi .npz={ed['weights_size_kb']:.2f} KB | max_diff={ed['max_diff_vs_sklearn_db']:.6f} dB | "
            f"SHA-256 {'OK' if ed['sha256_verified'] else 'FAIL'}"
        )
    print(f"\nZapisano wykres: {png_path}")
    print(f"Zapisano wyniki JSON: {json_path}")


if __name__ == "__main__":
    main()
