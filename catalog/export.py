"""Build the DM ledger's offline inventory from explicitly allowed fields."""
import json
from pathlib import Path
from .loader import load_catalog, select
from .magic import RARITY

WEB = Path(__file__).resolve().parents[1] / "web"
MERCHANTS = ("general_goods", "blacksmith", "magic", "jeweler", "stable", "tavern", "alchemist")


def inventory(items, year):
    rows = []
    for key, d in sorted(select(items, edition=year).items()):
        item = items[key]
        if "scroll_template" in item.tags or d.base_value_cp is None:
            continue
        shops = [m for m in MERCHANTS if m in d.supply.merchant_types]
        if not shops:
            continue
        row = dict(id=key, item=item.name, cost=d.base_value_cp, shops=shops,
                   availability=d.supply.availability, kind=d.category)
        if d.supply.minimum_size:
            row["minTier"] = ("village", "town", "city").index(d.supply.minimum_size)
        if d.units_per_package > 1 or d.unit != "each":
            row["unit"] = f"{d.units_per_package} {d.unit.replace('_', ' ')}"
        if d.magic:
            row.update(rank=RARITY.index(d.magic.rarity), kind=d.magic.kind)
            if d.magic.requires_attunement:
                row["attune"] = d.magic.prerequisite or "Required"
            if d.magic.kind == "scroll":
                row["level"] = d.effect.spell_level
                row["note"] = f"Save DC {d.effect.save_dc} · Attack +{d.effect.spell_attack_bonus}"
            elif d.effect and d.effect.effect:
                row["note"] = d.effect.effect
            elif d.description:
                row["note"] = d.description
        rows.append(row)
    return rows


def build():
    items = load_catalog()
    data = {y: inventory(items, y) for y in ("2014", "2024")}
    lines = ["const ledgerCatalog = {"]
    for year, rows in data.items():
        lines.append(f'  "{year}": [')
        lines.extend("    " + json.dumps(r, separators=(",", ":")).replace("<", r"\u003c") + "," for r in rows)
        lines.append("  ],")
    lines.append("}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (WEB / "stock.js").write_bytes(build().encode())
