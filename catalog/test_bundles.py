import unittest
from pydantic import ValidationError
from .bundles import quote_pack
from .loader import load_catalog, select
from .model import Market


class BundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_pack_prices(self):
        prices = {"burglars": 16, "diplomats": 39, "dungeoneers": 12,
                  "entertainers": 40, "explorers": 10, "priests": 33, "scholars": 40}
        for key, gp in prices.items():
            for edition in ("2014", "2024"):
                quote = quote_pack(self.items, key + "_pack", edition)
                expected = 19 if key == "priests" and edition == "2014" else gp
                self.assertEqual(quote.price_cp, expected * 100)
                if edition == "2024":
                    self.assertIsNotNone(quote.separate_cp)

    def test_explorer(self):
        old = quote_pack(self.items, "explorers_pack", "2014")
        new = quote_pack(self.items, "explorers_pack")
        self.assertEqual(old.quantities["mess_kit"], 1)
        self.assertNotIn("mess_kit", new.quantities)
        self.assertEqual(new.quantities["oil"], 2)
        self.assertEqual(new.separate_cp, 1000)
        self.assertEqual(old.separate_cp, 1000)

    def test_inventory_capacity(self):
        quote = quote_pack(self.items, "explorers_pack")
        stock = {k: 3 * n for k, n in quote.quantities.items()}
        stock["torch"] = 19
        self.assertEqual(quote.buildable(stock), 1)
        self.assertEqual(stock["torch"], 19)
        del stock["rope"]
        self.assertEqual(quote.buildable(stock), 0)

    def test_lot_and_unpriced_components(self):
        old = quote_pack(self.items, "burglars_pack", "2014")
        self.assertEqual(old.quantities["ball_bearings"], 1)
        self.assertEqual(self.items["ball_bearings"].resolve("2014").units_per_package, 1000)
        self.assertIsNone(old.separate_cp)
        self.assertNotIn("censer", select(self.items))
        self.assertEqual(quote_pack(self.items, "diplomats_pack").separate_cp, 4000)

    def test_invalid_components(self):
        for parts in ({"missing": 1}, {"rope": 0}, {"rope": -1}, {"explorers_pack": 1},
                      {"scholars_pack": 1}, {"piton": 1}):
            data = self.items["explorers_pack"].model_dump()
            data["editions"]["2024"]["components"] = parts
            others = [v for k, v in self.items.items() if k != "explorers_pack"]
            with self.assertRaises(ValidationError):
                Market(items=others + [data], stock=[], services=[], settlements=[])

    def test_tool_and_focus(self):
        self.assertEqual(len(select(self.items, category="tool")), 37)
        self.assertEqual(self.items["smiths_tools"].resolve().tool_ability, "strength")
        self.assertIn("arcane_wand", select(self.items, merchant="magic"))
        self.assertEqual(self.items["iron_spikes"].resolve().units_per_package, 10)
        self.assertIn("spellbook", select(self.items, category="spellcasting"))

    def test_non_pack(self):
        with self.assertRaises(ValueError):
            quote_pack(self.items, "backpack")
