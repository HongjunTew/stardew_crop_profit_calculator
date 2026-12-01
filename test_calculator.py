import json
import tempfile
import unittest
from pathlib import Path

import stardew_crop_profit_calculator as calc


class CalculatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.crops = calc.load_crops()

    def crop(self, name):
        return next(c for c in self.crops if c["name"] == name)

    def test_database_contains_1_6_crops(self):
        names = {c["name"] for c in self.crops}
        self.assertTrue({"Carrot", "Summer Squash", "Broccoli", "Powdermelon"} <= names)
        self.assertEqual(len(names), len(self.crops))

    def test_filter_is_sorted_and_multi_season(self):
        spring = calc.crops_for_season(self.crops, "Spring")
        self.assertEqual([c["name"] for c in spring], sorted(c["name"] for c in spring))
        self.assertIn("Coffee Bean", {c["name"] for c in spring})
        self.assertIn("Coffee Bean", {c["name"] for c in calc.crops_for_season(self.crops, "Summer")})
        self.assertNotIn("Cactus Fruit", {c["name"] for c in calc.crops_for_season(self.crops, "Spring", "Main farm")})
        self.assertIn("Cactus Fruit", {c["name"] for c in calc.crops_for_season(self.crops, "Spring", "Greenhouse")})

    def test_growth_boundary_and_regrowth(self):
        self.assertEqual(calc.harvest_days(1, self.crop("Parsnip"), "Spring"), [5])
        self.assertEqual(calc.harvest_days(1, self.crop("Green Bean"), "Spring"), [11, 14, 17, 20, 23, 26])
        self.assertEqual(calc.harvest_days(25, self.crop("Parsnip"), "Spring"), [])

    def test_profit_and_replanting(self):
        parsnip = self.crop("Parsnip")
        one = calc.calculate_crop(parsnip, "Spring", day=1)
        replanted = calc.calculate_crop(parsnip, "Spring", day=1, replant=True)
        self.assertEqual(one["harvests"], 1)
        self.assertEqual(replanted["harvests"], 6)
        self.assertEqual(one["net"], 15)

    def test_quality_and_processing(self):
        melon = self.crop("Melon")
        normal = calc.calculate_crop(melon, "Summer", quality="Normal")
        gold = calc.calculate_crop(melon, "Summer", quality="Gold", tiller=True)
        wine = calc.calculate_crop(melon, "Summer", processing="Wine or Juice", artisan=True)
        self.assertGreater(gold["gross"], normal["gross"])
        self.assertEqual(wine["unit_price"], 787.5)
        self.assertEqual(calc.quality_probabilities(0, "Deluxe Fertilizer")["Normal"], 0)

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "crops.json"
            path.write_text("{bad", encoding="utf-8")
            with self.assertRaises(calc.CropDataError): calc.load_crops(path)


if __name__ == "__main__":
    unittest.main()
