import json
from pathlib import Path
import unittest
from pydantic import ValidationError
from .model import Market, Source


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text())
        self.market = Market.model_validate(self.data)

    def test_editions(self):
        sword, cart = self.market.items
        self.assertEqual(sword.resolve().weapon.mastery, "Sap")
        self.assertIsNone(sword.resolve("2014").weapon.mastery)
        del self.data["items"][0]["editions"]["2024"]
        self.assertIsNone(Market.model_validate(self.data).items[0].resolve().weapon.mastery)
        self.assertEqual(cart.resolve().category, "vehicle")
        self.assertIsNone(cart.resolve().base_value_cp)

    def test_condition(self):
        self.assertEqual(self.market.stock[0].condition, "new")
        self.data["stock"][0]["condition"] = "worn"
        self.assertEqual(Market.model_validate(self.data).items[0].resolve().base_value_cp, 1500)

    def test_provider(self):
        village, city = self.market.settlements
        self.assertEqual(village.access(village.offerings[0]), "in_house")
        self.assertEqual([city.access(o) for o in city.offerings], ["referral", "in_house"])
        self.assertEqual(city.offerings[0].provider_id, city.offerings[1].provider_id)

    def test_reject_unqualified_or_remote(self):
        for provider in ["orrin", "mira"]:
            self.data["settlements"][1]["offerings"][0]["provider_id"] = provider
            with self.assertRaises(ValidationError):
                Market.model_validate(self.data)

    def test_service_is_not_stock(self):
        self.data["stock"][0]["item_id"] = "identify"
        with self.assertRaises(ValidationError):
            Market.model_validate(self.data)

    def test_reject_invalid_lots(self):
        for field, value in [("quantity", -1), ("asking_cp", 1.5), ("instance", {"id":"blade"})]:
            with self.assertRaises(ValidationError):
                Market.model_validate(dict(self.data, stock=[{**self.data["stock"][0], field:value}]))

    def test_homebrew_url(self):
        src = Source(title="DM notes", kind="homebrew", url="https://example.org/cart")
        self.assertEqual(src.url.path, "/cart")
        with self.assertRaises(ValidationError):
            Source(title="DM notes", kind="homebrew", url="javascript:void(0)")

    def test_round_trip(self):
        self.assertEqual(Market.model_validate_json(self.market.model_dump_json()), self.market)
