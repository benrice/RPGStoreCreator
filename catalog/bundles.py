"""Pack quantities count sellable lots, e.g. one bag of ball bearings."""
from dataclasses import dataclass
from typing import Mapping
from .model import Edition, Item


@dataclass(frozen=True)
class PackQuote:
    edition: Edition
    quantities: dict[str, int]
    price_cp: int | None
    separate_cp: int | None

    def buildable(self, stock: Mapping[str, int]) -> int:
        """Number of complete packs possible without consuming inventory."""
        return min(stock.get(key, 0) // qty for key, qty in self.quantities.items())


def quote_pack(items: Mapping[str, Item], key: str, edition: Edition = "2024") -> PackQuote:
    versions = items[key].editions
    if edition == "2024" and edition not in versions:
        edition = "2014"
    if edition not in versions or not versions[edition].components:
        raise ValueError(f"No {edition} pack definition for {key}")
    pack = versions[edition]
    total = 0
    for part, qty in pack.components.items():
        cost = items[part].editions[edition].base_value_cp
        if cost is None:
            total = None
            break
        total += cost * qty
    return PackQuote(edition, pack.components.copy(), pack.base_value_cp, total)
