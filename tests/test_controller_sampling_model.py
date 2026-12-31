#!/usr/bin/env python3
import unittest


class ControllerSamplingModel:
    def __init__(self, connected_ms, complete_ms):
        if complete_ms is not None and (connected_ms is None or complete_ms < connected_ms):
            raise ValueError("Håndtrykket kræver radioforbindelse og kan ikke afsluttes før den")
        self.connected_ms = connected_ms
        self.complete_ms = complete_ms

    def probe(self, now_ms):
        if self.complete_ms is not None and now_ms >= self.complete_ms:
            return "NONE"
        if self.connected_ms is not None and now_ms >= self.connected_ms:
            return "NOT_READY"
        return "NO_CONTROLLER"

    def sample(self, times_ms):
        return [self.probe(now_ms) for now_ms in times_ms]


class ControllerSamplingModelTests(unittest.TestCase):
    def test_handshake_observeres_mellem_to_aflaesninger(self):
        model = ControllerSamplingModel(connected_ms=5, complete_ms=25)
        self.assertEqual(
            model.sample([0, 20, 40]),
            ["NO_CONTROLLER", "NOT_READY", "NONE"],
        )

    def test_hurtigt_handshake_kan_blive_oversprunget(self):
        model = ControllerSamplingModel(connected_ms=5, complete_ms=15)
        self.assertEqual(model.probe(10), "NOT_READY")
        self.assertEqual(model.sample([0, 20]), ["NO_CONTROLLER", "NONE"])

    def test_manglende_radioforbindelse_forbliver_afbrudt(self):
        model = ControllerSamplingModel(connected_ms=None, complete_ms=None)
        self.assertEqual(
            model.sample([0, 20, 40]),
            ["NO_CONTROLLER", "NO_CONTROLLER", "NO_CONTROLLER"],
        )

    def test_ugyldig_tidsraekkefoelge_afvises(self):
        with self.assertRaises(ValueError):
            ControllerSamplingModel(connected_ms=20, complete_ms=10)
        with self.assertRaises(ValueError):
            ControllerSamplingModel(connected_ms=None, complete_ms=10)


if __name__ == "__main__":
    unittest.main(verbosity=1)
