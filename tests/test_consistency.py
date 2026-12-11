import tempfile
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from consistency import evaluate_minmax, load_sequence


class ConsistencyTests(unittest.TestCase):
    def test_comparison_uses_corresponding_position(self):
        # 10 fits position 2's interval, but must fail at position 1.
        result = evaluate_minmax([10, 10, 20], [[0, 1], [9, 11], [19, 21]])
        self.assertAlmostEqual(result["score"], 2 / 3)
        np.testing.assert_array_equal(result["original_inside"], [False, True, True])

    def test_inclusive_bounds_and_original_does_not_expand_them(self):
        reproduced = [[0, 1], [9, 11], [19, 21]]
        result = evaluate_minmax([0, 11, 19], reproduced)
        self.assertEqual(result["score"], 1.)
        np.testing.assert_array_equal(result["reproduced_fraction"], [1, 1, 1])
        changed = evaluate_minmax([999, 11, 19], reproduced)
        np.testing.assert_array_equal(result["upper"], changed["upper"])
        self.assertAlmostEqual(changed["score"], 2 / 3)

    def test_loader_excludes_index_and_out0(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            pd.DataFrame({"Unnamed: 0": [100], "Out2": [2],
                          "Out0": [999], "Out1": [1]}).to_csv(path / "repro.csv", index=False)
            pd.DataFrame({"Out0": [999]}).to_csv(path / "original.csv", index=False)
            original, reproduced = load_sequence(path / "repro.csv", path / "original.csv", 2)
            np.testing.assert_array_equal(reproduced, [[1, 2]])
            self.assertEqual(evaluate_minmax(original, reproduced)["score"], 0.)

    def test_invalid_dimensions_or_nonfinite_values_rejected(self):
        for original, reproduced in [([1], [[1], [2]]), ([1], [[np.nan]]),
                                      ([np.inf], [[1]]), ([], [])]:
            with self.subTest(original=original, reproduced=reproduced):
                with self.assertRaises(ValueError):
                    evaluate_minmax(original, reproduced)


if __name__ == "__main__":
    unittest.main()
