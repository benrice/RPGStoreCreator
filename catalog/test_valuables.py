from collections import Counter
import unittest

from .loader import load_catalog, select


class ValuablesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_loose_gem_prices(self):
        for edition in ("2014", "2024"):
            gems = select(self.items, edition=edition, category="gem")
            self.assertEqual(Counter(d.base_value_cp for d in gems.values()),
                             {1000: 12, 5000: 12, 10000: 10, 50000: 6,
                              100000: 8, 500000: 4})
            self.assertEqual(gems["pearl"].base_value_cp, 10000)
            self.assertEqual(gems["black_pearl"].base_value_cp, 50000)
            self.assertEqual(gems["diamond"].base_value_cp, 500000)

    def test_finished_pieces(self):
        for edition in ("2014", "2024"):
            pieces = select(self.items, edition=edition, category="jewelry", tag="art_object")
            self.assertEqual(Counter(d.base_value_cp for d in pieces.values()),
                             {2500: 2, 25000: 4, 75000: 2, 250000: 5, 750000: 2})
            self.assertFalse(pieces["aquamarine_circlet"].components)
            self.assertNotIn("signet_ring", pieces)
            self.assertEqual(select(self.items, edition=edition, merchant="jeweler")
                             ["signet_ring"].base_value_cp, 500)

    def test_edition_materials(self):
        bracelet = self.items["platinum_bracelet"]
        self.assertIn("sapphire", bracelet.resolve("2014").materials)
        self.assertIn("emerald", bracelet.resolve("2024").materials)
        cuff = self.items["ornate_gold_bracelet"]
        self.assertNotIn("gemstone", cuff.resolve("2014").materials)
        self.assertIn("gemstone", cuff.resolve("2024").materials)

    def test_jeweler_stock(self):
        for edition in ("2014", "2024"):
            rows = select(self.items, edition=edition, tag="treasure", merchant="jeweler")
            self.assertEqual(len(rows), 67)
            for key, d in rows.items():
                with self.subTest(key=key, edition=edition):
                    self.assertIn(edition, self.items[key].editions)
                    self.assertEqual((d.unit, d.units_per_package), ("each", 1))
                    self.assertIsNone(d.magic)
                    self.assertTrue(d.materials)
                    self.assertIn(edition, d.sources[0].title)
