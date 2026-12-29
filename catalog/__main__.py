"""Inspect catalog data from a terminal without running the web prototype."""
import argparse
from .bundles import quote_pack
from .loader import load_catalog, select


def main():
    items = load_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=["2014", "2024"], default="2024")
    parser.add_argument("--category")
    parser.add_argument("--merchant")
    parser.add_argument("--tag", help="Filter across categories, e.g. trade_good")
    parser.add_argument("--firearms", action="store_true")
    detail = parser.add_mutually_exclusive_group()
    detail.add_argument("--pack", help="Compare a pack with its components, e.g. explorers_pack")
    detail.add_argument("--item", help="Show a full definition by ID, e.g. longsword")
    args = parser.parse_args()
    rows = select(items, edition=args.edition, merchant=args.merchant,
                  category=args.category, firearms=args.firearms, tag=args.tag)
    if args.pack:
        if args.pack not in rows or not rows[args.pack].components:
            parser.error("No such pack with these filters")
        quote = quote_pack(items, args.pack, args.edition)
        print(f"{items[args.pack].name} ({quote.edition})")
        for key, qty in quote.quantities.items():
            value = items[key].editions[quote.edition].base_value_cp
            subtotal = "unpriced" if value is None else f"{qty * value / 100:.2f} gp"
            print(f"{qty:>3} x {items[key].name:25} {subtotal:>12}")
        if quote.price_cp is not None:
            print(f"Pack price: {quote.price_cp / 100:.2f} gp")
        if quote.separate_cp is None:
            print("Comparison unavailable. Some components have no listed price.")
        else:
            print(f"Bought separately: {quote.separate_cp / 100:.2f} gp")
            if quote.price_cp is not None:
                delta = quote.separate_cp - quote.price_cp
                print(f"Pack {'saves' if delta >= 0 else 'costs extra'}: {abs(delta) / 100:.2f} gp")
        return
    if args.item:
        if args.item not in rows:
            parser.error("No such item with these filters. Check edition and --firearms.")
        print(rows[args.item].model_dump_json(indent=2, exclude_none=True))
        return
    print(f"{'Item ID':22} {'Category':14} {'Rules':5} {'Per lot':>8} {'Unit':10} {'lb/lot':>8} {'gp/lot':>10}")
    for key, d in sorted(rows.items()):
        price = '-' if d.base_value_cp is None else f'{d.base_value_cp / 100:,.2f}'
        weight = '-' if d.weight_lb is None else f'{d.weight_lb:g}'
        rules = args.edition if args.edition in items[key].editions else "2014"
        print(f"{key:22} {d.category:14} {rules:5} {d.units_per_package:8} "
              f"{d.unit:10} {weight:>8} {price:>10}")
    print(f"{len(rows)} selected / {len(items)} catalog items")


if __name__ == "__main__":
    main()
