"""Suita testów automatycznych (unittest) dla pipeline'u EMC L1/L2 oraz runtime Edge.

DANE SYNTETYCZNE — testy weryfikują poprawność logiki detekcji, bramek fizycznych,
integralności SHA-256 oraz analizy STFT w warunkach syntetycznych S01-S10.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest

import numpy as np

SIM_DIR = os.path.dirname(os.path.abspath(__file__))
if SIM_DIR not in sys.path:
    sys.path.insert(0, SIM_DIR)

import jetson_l2_stft_worker as l2  # noqa: E402
import universal_emc_ml as uem  # noqa: E402


class TestEmcPipeline(unittest.TestCase):
    """8 testów kontraktowych logiki L1, S01-S10, SHA-256 oraz Procesu 2 L2."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.models: dict[str, uem.MlpResidualCusumDetector] = {}
        cls.manifests: dict[str, dict] = {}
        cls.tmp_models_dir = tempfile.mkdtemp(prefix="emc_test_models_")

        for pkey, profile in uem.VEHICLE_PROFILES.items():
            rng = np.random.default_rng(uem.DSP_CONFIG["seed"])
            x_tr, y_tr, ch4_tr, w2_tr = uem.collect_healthy_dataset(
                rng, profile, uem.DSP_CONFIG["train_windows"]
            )
            x_val, y_val, _, _ = uem.collect_healthy_dataset(
                rng, profile, uem.DSP_CONFIG["val_windows"]
            )
            det = uem.MlpResidualCusumDetector(profile)
            det.fit(x_tr, y_tr, ch4_tr, w2_tr, x_val, y_val)
            cls.models[pkey] = det
            cls.manifests[pkey] = uem.export_mlp_edge_bundle(det, cls.tmp_models_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp_models_dir, ignore_errors=True)

    def test_all_3_vehicles_continuous_normal_zero_false_alarms(self) -> None:
        """S01/S02: w ciągłej normalnej jeździe (60 okien) 0 fałszywych alarmów dla 3 pojazdów."""
        for idx, (pkey, profile) in enumerate(uem.VEHICLE_PROFILES.items()):
            rng = np.random.default_rng(101 + idx)
            det = self.models[pkey]
            det.reset_state()
            anomalies = 0
            faults = 0
            for _ in range(60):
                tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode="normal")
                res = det.predict_step(tcms, ext_w1, ext_w2)
                if res["status"] == uem.STATUS_ANOMALY:
                    anomalies += 1
                elif res["status"] == uem.STATUS_FAULT:
                    faults += 1
            self.assertEqual(anomalies, 0, f"Fałszywy alarm S01/S02 dla {pkey}")
            self.assertEqual(faults, 0, f"Fałszywa awaria S07 na normalnych danych dla {pkey}")

    def test_s07_sanity_clip_dead_and_tcms_correlation_lost(self) -> None:
        """S07: nasycenie CH2, przerwa CH1 oraz zawieszony czujnik (brak korelacji z TCMS)."""
        profile = uem.VEHICLE_PROFILES["ezt_3czl"]
        det = self.models["ezt_3czl"]
        rng = np.random.default_rng(202)

        for mode, count in [("sensor_clip_ch2", 5), ("sensor_dead_ch1", 5)]:
            det.reset_state()
            for _ in range(count):
                tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode=mode)
                res = det.predict_step(tcms, ext_w1, ext_w2)
                self.assertEqual(res["status"], uem.STATUS_FAULT)
                self.assertEqual(res["reason"], "S07_SANITY_FAIL")

        # Zawieszony czujnik CH1 (poprawny RMS, brak klipowania, ale brak korelacji z TCMS)
        det.reset_state()
        reasons = []
        statuses = []
        for _ in range(28):
            tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(
                rng, profile, mode="sensor_stuck_no_tcms_corr"
            )
            res = det.predict_step(tcms, ext_w1, ext_w2)
            statuses.append(res["status"])
            reasons.append(res["reason"])
        self.assertIn(uem.STATUS_FAULT, statuses[19:])
        self.assertIn("S07_TCMS_CORRELATION_LOST", reasons[19:])

    def test_s05_s06_external_and_tunnel_filtered_and_cusum_frozen(self) -> None:
        """S05/S06: obce RF i zmiana tunelu -> WYNIK_NIEJEDNOZNACZNY bez narastania CUSUM."""
        for pkey, mode in [("tramwaj", "external_rf"), ("metro", "tunnel_shift"), ("ezt_3czl", "external_rf")]:
            profile = uem.VEHICLE_PROFILES[pkey]
            det = self.models[pkey]
            det.reset_state()
            rng = np.random.default_rng(303)
            for _ in range(15):
                tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode=mode)
                res = det.predict_step(tcms, ext_w1, ext_w2)
                self.assertEqual(res["status"], uem.STATUS_AMBIGUOUS)
                self.assertEqual(res["cusum"], 0.0)

    def test_s08_frozen_baseline_catches_drift_while_adaptive_absorbs_it(self) -> None:
        """S08: zamrożona baza + CUSUM wykrywa powolny dryft, podczas gdy baza adaptacyjna EMA go wchłania."""
        profile = uem.VEHICLE_PROFILES["ezt_3czl"]
        det = self.models["ezt_3czl"]
        det.reset_state()
        rng = np.random.default_rng(404)

        ramps = np.concatenate([np.zeros(10), np.linspace(0.02, 0.28, 50)])
        frozen_alarm_step = None
        adaptive_mean_res = 0.0
        adaptive_alarm_steps = 0
        alpha_ema = 0.15

        for idx, sev in enumerate(ramps):
            mode = "normal" if sev == 0 else "filter_degrad"
            tcms = uem.TcmsContext(
                speed_kmh=float(rng.uniform(105.0, 120.0)),
                load_norm=float(rng.uniform(0.50, 0.60)),
                f_pwm_hz=2600.0,
                hvac_load=0.5,
                in_tunnel=0,
                sw_version=profile.sw_version,
            )
            sig_w1 = uem.simulate_node_signals(rng, profile, tcms, node_id="W1", mode=mode, severity=float(sev))
            sig_w2 = uem.simulate_node_signals(rng, profile, tcms, node_id="W2", mode=mode, severity=float(sev))
            ext_w1 = uem.extract_node_features(sig_w1)
            ext_w2 = uem.extract_node_features(sig_w2)
            res_frozen = det.predict_step(tcms, ext_w1, ext_w2)
            if res_frozen["status"] == uem.STATUS_ANOMALY and frozen_alarm_step is None:
                frozen_alarm_step = idx

            # Naiwna baza adaptacyjna aktualizująca średnią online
            raw_res_hf = float(np.mean(res_frozen["residuals_db"][2:4]))
            rel_res = raw_res_hf - adaptive_mean_res
            adaptive_mean_res = (1.0 - alpha_ema) * adaptive_mean_res + alpha_ema * raw_res_hf
            if abs(rel_res) > 3.5:
                adaptive_alarm_steps += 1

        self.assertIsNotNone(frozen_alarm_step, "Zamrożona baza powinna wykryć powolną degradację S08")
        self.assertGreater(det.cusum_state, det.cusum_h)
        self.assertEqual(adaptive_alarm_steps, 0, "Naiwna baza adaptacyjna wchłonęła powolny dryft")

    def test_s09_sw_version_mismatch_triggers_recalibration_flag(self) -> None:
        """S09: zmiana wersji SW w TCMS blokuje fałszywy alarm i zwraca flagę S09."""
        profile = uem.VEHICLE_PROFILES["ezt_3czl"]
        det = self.models["ezt_3czl"]
        det.reset_state()
        rng = np.random.default_rng(505)
        for _ in range(10):
            tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode="sw_update")
            res = det.predict_step(tcms, ext_w1, ext_w2)
            self.assertEqual(res["status"], uem.STATUS_AMBIGUOUS)
            self.assertEqual(res["reason"], "S09_SW_VERSION_MISMATCH")

    def test_physical_limits_s04_wrong_side_and_s10_out_of_band_unobservable(self) -> None:
        """S04 (zła strona ekranu) oraz S10 (>800 kHz): jawnie niewykrywalne (0 alarmów)."""
        profile = uem.VEHICLE_PROFILES["ezt_3czl"]
        det = self.models["ezt_3czl"]
        rng = np.random.default_rng(606)

        for mode in ("wrong_side_shield", "out_of_band_hf"):
            det.reset_state()
            alarms = 0
            for _ in range(15):
                tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode=mode)
                res = det.predict_step(tcms, ext_w1, ext_w2)
                if res["status"] == uem.STATUS_ANOMALY:
                    alarms += 1
            self.assertEqual(alarms, 0, f"Przypadek {mode} powinien pozostać niewykrywalny fizycznie")

    def test_standalone_runtime_sha256_integrity_and_tamper_detection(self) -> None:
        """StandaloneEdgeRuntime: weryfikuje zgodność z sklearn oraz wykrywa uszkodzenie 1 bajta .npz."""
        profile = uem.VEHICLE_PROFILES["ezt_3czl"]
        det = self.models["ezt_3czl"]
        manifest_path = self.manifests["ezt_3czl"]["manifest_path"]
        rt = uem.StandaloneEdgeRuntime(manifest_path, profile)

        rng = np.random.default_rng(707)
        det.reset_state()
        rt.reset_state()
        for _ in range(25):
            tcms, ext_w1, ext_w2 = uem.simulate_vehicle_step(rng, profile, mode="normal")
            r_sk = det.predict_step(tcms, ext_w1, ext_w2)
            r_rt = rt.predict_step(tcms, ext_w1, ext_w2)
            self.assertEqual(r_sk["status"], r_rt["status"])
            self.assertLess(float(np.max(np.abs(r_sk["residuals_db"] - r_rt["residuals_db"]))), 1e-4)

        # Uszkodzenie 1 bajta w kopii pliku wag powinno zostać zablokowane przez SHA-256
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(manifest_path, "r", encoding="utf-8") as fh:
                manifest = json.load(fh)
            dst_manifest = os.path.join(tmpdir, os.path.basename(manifest_path))
            dst_weights = os.path.join(tmpdir, manifest["weights_file"])
            shutil.copy2(manifest_path, dst_manifest)
            shutil.copy2(self.manifests["ezt_3czl"]["weights_path"], dst_weights)

            with open(dst_weights, "r+b") as fh:
                data = bytearray(fh.read())
                data[-10] ^= 0xFF
                fh.seek(0)
                fh.write(data)

            with self.assertRaises(ValueError):
                uem.StandaloneEdgeRuntime(dst_manifest, profile)

    def test_jetson_l2_stft_worker_distinguishes_arc_filter_bonding_and_ambiguous(self) -> None:
        """Proces 2 (STFT): odróżnia łuk pantografu, filtr CM, bonding i przypadek niejednoznaczny."""
        rng = np.random.default_rng(l2.L2_CONFIG["seed"])
        ref_dump = l2.simulate_raw_event_dump(rng, mode="normal_ref")
        worker = l2.JetsonL2DumpWorker(ref_dump)

        expected = {
            "pantograph_arc": "PANTOGRAPH_ARC_TRANSIENT",
            "filter_cm_degrad": "L2_FILTER_CM_OR_SHIELD",
            "bonding_degrad": "L2_BONDING_DEGRADATION",
            "ambiguous_overlap": "L2_AMBIGUOUS_REQUIRES_SERVICE",
        }
        for mode, exp_label in expected.items():
            dump = l2.simulate_raw_event_dump(rng, mode=mode)
            res = worker.analyze_dump(dump, mode_tag=mode)
            self.assertEqual(res.label, exp_label)


if __name__ == "__main__":
    unittest.main(verbosity=2)
