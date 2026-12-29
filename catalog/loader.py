"""Load all item definitions and select the stock candidates for a campaign."""
from pathlib import Path
from pydantic import TypeAdapter
from .magic import expand_magic
from .model import Definition, Edition, Item, Market, by_id

DATA = Path(__file__).with_name("data")
ITEMS = TypeAdapter(list[Item])


def load_catalog(directory: Path = DATA) -> dict[str, Item]:
    items = []
    for path in sorted(directory.glob("*.json")):
        try:
            batch = ITEMS.validate_json(path.read_bytes())
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        for item in batch:
            if item.resolve().category != path.stem:
                raise ValueError(f"{item.id}: wrong category file {path.name}")
        items.extend(batch)
    if not items:
        raise ValueError(f"No items found in {directory}")
    if directory.resolve() == DATA.resolve():
        items.extend(list(expand_magic(items)))
    Market(items=items, services=[], settlements=[])
    return by_id(items)


def select(items: dict[str, Item], *, edition: Edition = "2024",
           category: str | None = None, merchant: str | None = None,
           firearms: bool = False, tag: str | None = None) -> dict[str, Definition]:
    """Use 2014 as fallback for 2024, but never leak newer records into 2014."""
    if edition not in ("2014", "2024"):
        raise ValueError("Expected 2014 or 2024")
    result = {}
    for key, item in items.items():
        if not item.active or ("firearm" in item.tags and not firearms):
            continue
        if edition == "2014" and edition not in item.editions:
            continue
        if tag and tag not in item.tags:
            continue
        definition = item.resolve(edition)
        if category and definition.category != category:
            continue
        if not definition.supply.tradeable or definition.supply.availability == "unavailable":
            continue
        if merchant and merchant not in definition.supply.merchant_types:
            continue
        result[key] = definition
    return result
