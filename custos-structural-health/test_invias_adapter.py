import tempfile
import unittest
from pathlib import Path

from invias_adapter import load_invias_csv


class InviasAdapterTests(unittest.TestCase):
    def test_loads_public_inventory_shape(self):
        content = (
            "nombre,carretera,administrador,material,luz_total,fecha_de_inspecci_n\n"
            "PUENTE DEMOSTRACION,RUTA 01,INVIAS,20,42.5,2026-01-15\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "puentes.csv"
            path.write_text(content, encoding="utf-8")
            records = load_invias_csv(path)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].material_code, 20)
        self.assertEqual(records[0].total_span_m, 42.5)

    def test_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"
            path.write_text("nombre\nPuente\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing INVÍAS columns"):
                load_invias_csv(path)


if __name__ == "__main__":
    unittest.main()
