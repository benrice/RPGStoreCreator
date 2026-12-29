import unittest

from .loader import load_catalog, select


class TradeGoodsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_prices_in_copper_per_lot(self):
        prices = dict(wheat=1, flour=2, chicken=2, salt=5, iron=10, canvas=10,
                      copper=50, cotton_cloth=50, ginger=100, goat=100,
                      cinnamon=200, pepper=200, sheep=200, cloves=300, pig=300,
                      silver=500, linen=500, silk=1000, cow=1000, saffron=1500,
                      ox=1500, gold=5000, platinum=50000)
        for edition in ("2014", "2024"):
            goods = select(self.items, tag="trade_good", edition=edition)
            self.assertEqual({k: d.base_value_cp for k, d in goods.items()}, prices)
            for key in goods:
                self.assertIn(edition, self.items[key].editions)

    def test_lots(self):
        for edition, pounds, silk_unit in [("2014", 1, "sq_yd"), ("2024", 2, "lb")]:
            goods = select(self.items, edition=edition, tag="trade_good")
            self.assertEqual(goods["flour"].units_per_package, pounds)
            self.assertEqual(goods["flour"].unit, "lb")
            self.assertEqual(goods["silk"].unit, silk_unit)
            for key, item in goods.items():
                with self.subTest(key=key, edition=edition):
                    if item.unit == "lb":
                        self.assertEqual(item.weight_lb, item.units_per_package)
                    else:
                        self.assertIsNone(item.weight_lb)

    def test_livestock(self):
        animals = select(self.items, category="animal", tag="trade_good")
        self.assertEqual(set(animals), {"chicken", "goat", "sheep", "pig", "cow", "ox"})
        for animal in animals.values():
            self.assertEqual(animal.unit, "head")
            self.assertFalse(animal.stackable)

    def test_tag_and_merchant_filters(self):
        metals = select(self.items, tag="trade_good", merchant="jeweler")
        self.assertEqual(set(metals), {"silver", "gold", "platinum"})
        self.assertEqual(select(self.items, tag="trade_good", category="provision"), {})
