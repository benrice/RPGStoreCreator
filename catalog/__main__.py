"""Inspect catalog data from a terminal without running the web prototype."""
import argparse
from .loader import load_catalog, select


def main():
    items = load_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=["2014", "2024"], default="2024")
    parser.add_argument("--category")
    parser.add_argument("--merchant")
    parser.add_argument("--firearms", action="store_true")
    parser.add_argument("--item", help="Show a full definition by ID, e.g. longsword")
    args = parser.parse_args()
    rows = select(items, edition=args.edition, merchant=args.merchant,
                  category=args.category, firearms=args.firearms)
    if args.item:
        if args.item not in rows:
            parser.error("No such item with these filters. Check edition and --firearms.")
        print(rows[args.item].model_dump_json(indent=2, exclude_none=True))
        return
    print(f"{'Item ID':22} {'Category':14} {'Per lot':>8} {'lb/lot':>8} {'gp/lot':>10}")
    for key, d in sorted(rows.items()):
        price = '-' if d.base_value_cp is None else f'{d.base_value_cp / 100:,.2f}'
        weight = '-' if d.weight_lb is None else f'{d.weight_lb:g}'
        print(f"{key:22} {d.category:14} {d.units_per_package:8} {weight:>8} {price:>10}")
    print(f"{len(rows)} selected / {len(items)} catalog items")


if __name__ == "__main__":
    main()
