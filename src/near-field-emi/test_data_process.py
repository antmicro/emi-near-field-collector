import unittest

import pandas as pd

from data_process import remove_background


class BackgroundTest(unittest.TestCase):
    def setUp(self):
        self.main = pd.DataFrame(
            [(0, 1, 10, 20), (0, 1, 11, 25), (0, 2, 10, 30), (1, 2, 10, 34)],
            columns=["x", "y", "f", "a"],
        )
        self.background = self.main.assign(a=[1, 2, 3, 4])

    def test_pairs_by_position_and_frequency_in_main_order(self):
        for order in ([0, 1, 2, 3], [2, 3, 1, 0]):
            with self.subTest(order=order):
                background = self.background.iloc[order].reset_index(drop=True)
                result = remove_background(background, self.main.copy())
                self.assertEqual(result["a"].tolist(), [19, 23, 27, 30])
                self.assertTrue(result[["x", "y", "f"]].equals(self.main[["x", "y", "f"]]))

    def test_keeps_frequency_tolerance(self):
        result = remove_background(self.background.assign(f=self.background.f + 0.01), self.main)
        self.assertEqual(result["a"].tolist(), [19, 23, 27, 30])

    def test_rejects_incomplete_or_ambiguous_grids(self):
        duplicate = self.background.iloc[[0, 0, 2, 3]]
        for invalid in (self.background.iloc[:-1], duplicate, self.background.assign(y=7)):
            for background, main in ((invalid, self.main), (self.main, invalid)):
                with self.subTest(rows=len(background)), self.assertRaises(ValueError):
                    remove_background(background.copy(), main.copy())


if __name__ == "__main__":
    unittest.main()
