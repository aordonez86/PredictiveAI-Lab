import unittest
from mosaic import audit, valid_mask, evaluate


class MaskTests(unittest.TestCase):
    def test_classes(self):
        mask = valid_mask([list(range(12))])
        self.assertEqual([i for i,v in enumerate(mask[0]) if v], [4,5,6])

    def test_disk(self):
        grid = [[4,4,4],[4,9,4],[4,4,4]]
        self.assertEqual(audit(grid,1)["usable"],4)
        self.assertEqual(audit(grid,2)["usable"],0)

    def test_invalid_grid(self):
        for grid in ([], [[4],[5,6]], [[True]], [[12]]):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                valid_mask(grid)

    def test_no_data(self):
        self.assertEqual(audit([[0,0]])["coverage"],0)

    def test_monotone(self):
        grid = [[4,4,9,4,4,4]]
        self.assertGreaterEqual(audit(grid,1)["usable"],audit(grid,2)["usable"])

    def test_paired(self):
        result = evaluate()
        self.assertEqual(result["scenes"],120)
        for group in ("dense","sparse"):
            rows = [x for x in result["policies"] if x["regime"]==group]
            self.assertGreater(rows[0]["contaminated_kept"],rows[2]["contaminated_kept"])
