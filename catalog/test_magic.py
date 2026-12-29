import unittest

from .export import WEB, build, inventory
from .loader import load_catalog, select


class MagicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()

    def test_scrolls(self):
        for year in ("2014", "2024"):
            scrolls = select(self.items, edition=year, tag="named_scroll")
            for level, gp in enumerate([30, 50, 200, 300, 2000, 3000, 20000, 25000, 30000, 100000]):
                choices = [d for d in scrolls.values() if d.effect.spell_level == level]
                self.assertEqual(len(choices), 4)
                for d in choices:
                    self.assertTrue(d.consumable and d.effect.spell_id)
                    self.assertEqual(d.effect.uses, 1)
                    self.assertEqual(d.base_value_cp, gp * 100)
                    self.assertEqual(d.effect.save_dc, d.effect.spell_attack_bonus + 8)
            self.assertEqual(scrolls["scroll_of_fireball"].effect.save_dc, 15)
            self.assertEqual(scrolls["scroll_of_wish"].magic.rarity, "legendary")

    def test_potions(self):
        self.assertEqual(len(select(self.items, tag="potion")), 33)
        for year, activation in (("2014", "action"), ("2024", "bonus_action")):
            rows = select(self.items, edition=year, merchant="alchemist", tag="potion")
            self.assertEqual(rows["potion_of_healing"].base_value_cp, 5000)
            self.assertEqual(rows["potion_of_supreme_healing"].effect.effect, "10d4 + 20 HP")
            for d in rows.values():
                self.assertEqual(d.effect.activation, activation)
        self.assertEqual(self.items["potion_of_invisibility"].resolve("2014").magic.rarity, "very_rare")
        self.assertEqual(self.items["potion_of_invisibility"].resolve().magic.rarity, "rare")

    def test_gear(self):
        for year in ("2014", "2024"):
            rows = select(self.items, edition=year)
            self.assertEqual(rows["war_pick_plus_2"].weapon.attack_bonus, 2)
            self.assertEqual(rows["war_pick_plus_2"].weapon.damage_bonus, 2)
            self.assertEqual(rows["war_pick"].weapon.attack_bonus, 0)
            self.assertEqual(rows["plate_armor_plus_1"].base_value_cp, 550000)
            self.assertEqual(rows["shield_plus_1"].armor.ac_bonus, 3)
            self.assertTrue(rows["mace_of_disruption"].magic.requires_attunement)
            self.assertFalse(rows["bag_of_holding"].magic.requires_attunement)
            self.assertEqual(rows["holy_avenger_longsword"].magic.prerequisite, "Paladin")

    def test_export(self):
        self.assertEqual((WEB / "stock.js").read_text(), build(), "Run python -m catalog.export")
        for year in ("2014", "2024"):
            rows = inventory(self.items, year)
            self.assertFalse(any(r["id"].startswith("spell_scroll_") for r in rows))
            self.assertFalse(any("dm_curse" in r for r in rows))
            self.assertEqual(sum(r["kind"] == "scroll" for r in rows), 40)
