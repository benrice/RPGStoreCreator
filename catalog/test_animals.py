import unittest

from .loader import load_catalog, select


class AnimalAndVehicleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_roles_and_merchants(self):
        for role in ("mount", "companion", "working_animal"):
            self.assertIn("mastiff", select(self.items, tag=role))
        self.assertIn("mastiff", select(self.items, merchant="animal_merchant"))
        self.assertIn("ox", select(self.items, tag="draft", merchant="livestock_dealer"))
        stable = select(self.items, merchant="stable")
        self.assertNotIn("elephant", stable)
        self.assertEqual(stable["riding_horse"].base_value_cp, 7500)
        self.assertIsNone(stable["riding_horse"].weight_lb)

    def test_legacy_and_saddle_fittings(self):
        current = select(self.items)
        for key in ("donkey", "bit_and_bridle", "saddlebags", "pack_saddle"):
            self.assertEqual(set(self.items[key].editions), {"2014"})
            self.assertEqual(current[key], self.items[key].editions["2014"])
        for kind in ("riding", "military", "exotic"):
            saddle = current[kind + "_saddle"]
            self.assertIn("bridle", saddle.description)
            self.assertFalse(saddle.components)

    def test_feed(self):
        feed = select(self.items, merchant="stable")["animal_feed"]
        self.assertEqual((feed.unit, feed.base_value_cp, feed.weight_lb), ("day", 5, 10))
        self.assertTrue(feed.consumable and feed.stackable)

    def test_barding(self):
        for edition in ("2014", "2024"):
            armor = select(self.items, edition=edition, category="armor")
            barding = select(self.items, edition=edition, tag="barding")
            self.assertEqual({self.items[k].base_item_id for k in barding},
                             {k for k, d in armor.items() if not d.magic} - {"shield"})
            for key, gear in barding.items():
                with self.subTest(edition=edition, key=key):
                    base = armor[self.items[key].base_item_id]
                    self.assertEqual(gear.base_value_cp, 4 * base.base_value_cp)
                    self.assertEqual(gear.weight_lb, 2 * base.weight_lb)

    def test_vehicles(self):
        for edition in ("2014", "2024"):
            land = select(self.items, edition=edition, category="vehicle", merchant="wheelwright")
            boats = select(self.items, edition=edition, category="vehicle", merchant="shipwright")
            self.assertEqual(set(land), {"cart", "wagon", "carriage", "chariot", "sled"})
            self.assertEqual(set(boats), {"rowboat", "keelboat", "sailing_ship",
                                          "galley", "warship", "longship"})
            self.assertEqual(land["wagon"].weight_lb, 400)
            self.assertEqual(boats["galley"].base_value_cp, 3000000)
