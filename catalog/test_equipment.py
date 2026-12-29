from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from .loader import load_catalog, select


class EquipmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_catalog()
        cls.current = select(cls.items, firearms=True)
        cls.legacy = select(cls.items, edition="2014", firearms=True)

    def test_coverage(self):
        def equipment(rows):
            return Counter(d.category for key, d in rows.items()
                           if not d.magic and (d.category in {"weapon", "armor", "ammunition"} or key == "net"))
        self.assertEqual(equipment(self.current),
                         dict(weapon=38, armor=13, ammunition=5, gear=1))
        self.assertEqual(equipment(self.legacy),
                         dict(weapon=37, armor=13, ammunition=4))
        self.assertEqual(sum(len(i.editions) for i in self.items.values()
                             if not i.resolve().magic and (i.resolve().category in {"weapon", "armor", "ammunition"}
                             or i.id == "net")), 111)

    def test_fields(self):
        for item in self.items.values():
            for edition, d in item.editions.items():
                with self.subTest(item=item.id, edition=edition):
                    if d.base_value_cp is None:
                        self.assertFalse(d.supply.tradeable)
                    else:
                        self.assertGreater(d.base_value_cp, 0)
                    self.assertTrue(d.sources[0].url)
                    if d.supply.tradeable:
                        self.assertTrue(d.supply.merchant_types)
                    self.assertEqual(d.weapon is not None, d.category == 'weapon')
                    self.assertEqual(d.armor is not None, d.category == 'armor')
                    if d.weapon:
                        self.assertEqual(bool(d.weapon.mastery), edition == "2024")
                        if d.weapon.range_ft:
                            self.assertLess(*d.weapon.range_ft)

    def test_net(self):
        self.assertEqual(self.current['net'].category, 'gear')
        self.assertEqual(self.legacy['net'].weapon.range_ft, (5, 15))
        self.assertEqual(self.legacy['net'].weapon.damage, 'none')
        self.assertIn('net', select(self.items, edition='2014', category='weapon'))

    def test_weapons(self):
        self.assertEqual(self.current['longsword'].weapon.mastery, 'Sap')
        self.assertEqual(self.current['longsword'].base_value_cp, 1500)
        self.assertEqual(self.current['trident'].weapon.versatile_damage, '1d10')
        self.assertEqual(self.legacy['trident'].weapon.versatile_damage, '1d8')
        self.assertEqual(self.current['warhammer'].weight_lb, 5)
        self.assertEqual(self.legacy['warhammer'].weight_lb, 2)
        self.assertEqual(self.current['dart'].weight_lb, .25)
        self.assertIsNone(self.current['sling'].weight_lb)

    def test_armor(self):
        shield = self.current['shield'].armor
        self.assertIsNone(shield.base_ac)
        self.assertEqual(shield.ac_bonus, 2)
        self.assertEqual(self.current['half_plate_armor'].armor.dex_cap, 2)
        self.assertEqual(self.current['plate_armor'].base_value_cp, 150000)
        self.assertTrue(self.current['chain_mail'].armor.stealth_disadvantage)
        self.assertEqual(self.current['chain_mail'].armor.strength_required, 13)

    def test_ammunition(self):
        for edition in (self.legacy, self.current):
            for key, count, price, weight in [('arrows',20,100,1), ('crossbow_bolts',20,100,1.5),
                                              ('sling_bullets',20,4,1.5), ('blowgun_needles',50,100,1)]:
                d = edition[key]
                self.assertEqual((d.units_per_package, d.base_value_cp, d.weight_lb),
                                 (count, price, weight))
                self.assertTrue(d.stackable and d.consumable)

    def test_firearms_opt_in(self):
        extras = {'pistol', 'musket', 'firearm_bullets'}
        self.assertEqual(self.current.keys() - select(self.items).keys(), extras)
        self.assertEqual(extras & self.legacy.keys(), set())
        self.assertEqual(set(select(self.items, merchant='gunsmith', firearms=True)), extras)

    def test_merchant(self):
        smith = select(self.items, merchant='blacksmith')
        self.assertTrue({'shield', 'plate_armor', 'longsword'} <= smith.keys())
        self.assertNotIn('plate_armor', select(self.items, merchant='general_goods'))

    def test_bad_data(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / 'armor.json'
            with self.assertRaisesRegex(ValueError, 'No items'):
                load_catalog(root)
            shield = self.items['shield'].model_dump_json()
            path.write_text(f'[{shield},{shield}]', encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'Duplicate ID'):
                load_catalog(root)
            path.write_text('[{}]', encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'armor.json'):
                load_catalog(root)
