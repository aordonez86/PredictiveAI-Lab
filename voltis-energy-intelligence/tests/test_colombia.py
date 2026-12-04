import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from colombia import normalize, replay, missing_months


class ColombiaTests(unittest.TestCase):
    def test_duplicate(self):
        r={"tipodetarifa":"No Residencial","tipodedato":"Industrial y Comercial","tipodeinformacion":"Monomia","nivel":"I","year":"2021","mes":"Enero","propiedadepm":"500","compartido":"480","propiedaddelcliente":"450"}
        with self.assertRaises(ValueError):
            normalize([r,r])

    def test_gap(self):
        self.assertEqual(missing_months([{"month":"2020-12"},{"month":"2021-02"}]),["2021-01"])

    def test_replay(self):
        r=replay()
        self.assertEqual(len(r["history"]),60)
        self.assertAlmostEqual(r["flat_shift"]["savings_cop"],0)
        for clients in r["clients"].values():
            for c in clients:
                self.assertGreaterEqual(c["reference_cop"],c["solar_cop"])
                self.assertGreaterEqual(c["solar_cop"],c["storage_cop"])


if __name__=="__main__":
    unittest.main()
