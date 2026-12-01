import unittest
from fortis import Scenario, allocations, cvar, generate, simulate, evaluate


class FortisTests(unittest.TestCase):
    def test_exhaustive(self):
        options = allocations()
        self.assertEqual(len(options), 28)
        self.assertEqual(len(set(options)), 28)
        self.assertTrue(all(sum(a) == 6 and min(a) >= 0 for a in options))

    def test_conservation(self):
        scenario = generate(2, 1)[0]
        result = simulate(scenario, (2, 2, 2))
        self.assertEqual(result["demand"], result["served"] + result["final_backlog"])
        self.assertEqual(result["loss"], sum(map(sum, result["history"])))

    def test_no_backlog(self):
        result = simulate(Scenario(((1, 1, 1),), ((5, 5, 5),), "test"), (2, 2, 2))
        self.assertEqual(result["loss"], 0)
        self.assertEqual(result["served"], 3)

    def test_carry_over(self):
        s = Scenario(((15, 0, 0), (0, 0, 0)), ((0, 0, 0), (0, 0, 0)), "test")
        result = simulate(s, (1, 2, 3))
        self.assertEqual(result["history"], [[8, 0, 0], [1, 0, 0]])
        self.assertEqual(result["loss"], 9)

    def test_invalid_allocation(self):
        for allocation in ((1, 2, 2), (-1, 3, 4), (2.0, 2, 2)):
            with self.assertRaises(ValueError):
                simulate(generate(2, 1)[0], allocation)

    def test_tail_fraction(self):
        self.assertAlmostEqual(cvar([1, 2, 3, 4, 5], .7), (5 + .5 * 4) / 1.5)
        self.assertAlmostEqual(cvar([1, 2, 3], 0), 2)
        with self.assertRaises(ValueError):
            cvar([], .9)

    def test_repeatability(self):
        self.assertEqual(generate(8, 5), generate(8, 5))
        self.assertNotEqual(generate(8, 5), generate(9, 5))

    def test_paired_equal(self):
        result = evaluate({"equal": (2, 2, 2), "copy": (2, 2, 2)}, generate(8, 20))
        self.assertEqual(result["copy"]["bootstrap_interval"], [0, 0])


if __name__ == "__main__":
    unittest.main()
