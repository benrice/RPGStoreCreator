import unittest

from .loader import load_catalog, select


class ProvisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_meal_prices_and_units(self):
        tiers = "squalid poor modest comfortable wealthy aristocratic".split()
        for edition, unit, prices in [
            ("2014", "day", [3, 6, 30, 50, 80, 200]),
            ("2024", "meal", [1, 2, 10, 20, 30, 60]),
        ]:
            menu = select(self.items, edition=edition, merchant="inn")
            for tier, price in zip(tiers, prices):
                with self.subTest(edition=edition, tier=tier):
                    meal = menu["meal_" + tier]
                    self.assertEqual((meal.unit, meal.base_value_cp), (unit, price))

    def test_drink_lots_and_fallback(self):
        menu = select(self.items, merchant="tavern")
        legacy = select(self.items, merchant="tavern", edition="2014")
        self.assertEqual(menu["wine_common"].unit, "bottle")
        self.assertEqual(legacy["wine_common"].unit, "pitcher")
        self.assertEqual(menu["ale_mug"].base_value_cp, 4)
        for key, unit, price in [
            ("ale_gallon", "gallon", 20), ("meat", "chunk", 30),
            ("banquet", "person", 1000),
        ]:
            self.assertNotIn("2024", self.items[key].editions)
            self.assertEqual(menu[key], legacy[key])
            self.assertEqual((menu[key].unit, menu[key].base_value_cp), (unit, price))

    def test_general_goods(self):
        stock = select(self.items, merchant="general_goods", category="provision")
        self.assertTrue({"bread", "cheese", "rations"} <= stock.keys())
        self.assertFalse(any(d.subcategory == "meal" for d in stock.values()))
        self.assertEqual(stock["bread"].base_value_cp, 2)
        self.assertEqual(stock["cheese"].unit, "wedge")
        ration = stock["rations"]
        self.assertEqual((ration.unit, ration.weight_lb, ration.base_value_cp),
                         ("day", 2, 50))
