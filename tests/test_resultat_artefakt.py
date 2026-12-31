#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from resultat_artefakt import (
    CONFLICTING,
    LIMITED_FORMAT,
    NO_LIMIT_FORMAT,
    UNKNOWN,
    identify_format,
)


class ResultArtifactTests(unittest.TestCase):
    def test_historical_photo_format(self):
        text = """TILDELING: 14649 MS / 2000
AFBRYD/GENFORBIND GENNEMFOERT: 9/9
INDDATA: REGISTRERET TAST TIL SIMULERINGSSVAR
KANALBASERET TILDELING - IKKE CONTROLLER ID"""
        self.assertEqual(identify_format(text), LIMITED_FORMAT)

    def test_no_limit_source_format(self):
        text = """TILDELING: 9070 MS  MASKE 7
AFBRYD/GENFORBIND GENNEMFOERT: 9/9
TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING"""
        self.assertEqual(identify_format(text), NO_LIMIT_FORMAT)

    def test_incomplete_format_is_unknown(self):
        self.assertEqual(identify_format("TILDELING: 9070 MS  MASKE 7"), UNKNOWN)

    def test_intermediate_format_is_unknown(self):
        text = """TILDELING: 9070 MS  MASKE 7
TIDER UDEN NUMERISK GRANSE - SUBJEKTIV VURDERING"""
        self.assertEqual(identify_format(text), UNKNOWN)

    def test_conflicting_formats_are_rejected(self):
        text = """TILDELING: 14649 MS / 2000
TILDELING: 9070 MS  MASKE 7
TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING"""
        self.assertEqual(identify_format(text), CONFLICTING)

    def test_current_source_uses_no_limit_format(self):
        source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
        self.assertIn("TILDELING: %u MS  MASKE %u", source)
        self.assertIn("TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING", source)
        self.assertNotIn("TILDELING: %u MS / 2000", source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
