# Catalog model · v1.0.0

Run from the repository root with Python 3.10+ in a virtual environment.

    python -m pip install -r catalog/requirements.txt
    python -m unittest discover -s catalog -t . -v

The example is a test fixture. It contains invented fees, times and stock rules.
Keep these files outside web/. Market is a validation model for DM data, not
a player response or a required database layout. Exclude secrets, private links,
curses, provider notes and unidentified details from future public views.
Do not commit private campaign data to the public repository.

## Decisions

- A stable item ID groups complete edition definitions. Prefer 2024, fall back
  to 2014. Homebrew is a source kind and can use either ruleset. Attach any
  number of source references with optional HTTP(S) links. No scraping required.
- Magic is optional. Base item links express lineage only. Automatic enchantment
  application and edition merging are outside this iteration.
- Prices apply to a package and use whole copper. Missing means unpriced.
  Stock lots hold the condition and shop overrides. Existing stock imported
  without a condition defaults to new. Condition never adjusts prices yet.
  Split a mixed lot by condition. A unique instance goes in its own lot.
- Vehicles, animals and property can use ordinary catalog entries. Defer their
  specialized rules. Services have units and fees, with no stock or condition.
- Create settlement NPCs before generating service offerings. Pick a qualified
  keeper or a local specialist. Skip an offer if nobody qualifies. Several
  shops can share a specialist. A referral may limit eligible item categories.
  Compute access from the provider and keeper IDs. Turnaround includes waiting.
  Settlement size can influence provider supply later. No automatic generator,
  spell resolution, time advancement or pricing engine is included.
- This package has no runtime connection to the live static prototype.

## Equipment catalog

From the project root, preview the data without an AWS connection.

    python -m catalog
    python -m catalog --merchant blacksmith
    python -m catalog --category ammunition --firearms
    python -m catalog --item trident --edition 2014
    python -m catalog --item trident --edition 2024

The JSON arrays under data/ are the source of truth for the Python catalog.
Keep one record per stable item ID, grouped by the default edition category.
The net lives in gear.json and appears in 2014 weapon queries. The former
example.json remains a separate test fixture. Do not combine it with data/.

Use loader.load_catalog() for all records and loader.select() for active items.
Selection prefers 2024 with fallback to 2014. Explicit 2014 selection is strict.
Firearms and their ammunition require firearms=True. Price in copper and
weight in pounds apply to one package. A missing weight means unspecified.
The 2014 net uses "none" for both damage fields. A shield adds to AC.

Merchant eligibility, availability and restocking are editable campaign
assumptions. Merchant filters show eligible goods before settlement size,
stock rolls and shop overrides. They do not change any live inventories.
Run `python -m catalog.export` to refresh web/stock.js after catalog edits.

## Attribution for catalog/data

This work includes material taken from the System Reference Document 5.1 (“SRD 5.1”) by Wizards of the Coast LLC and available at https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1 is licensed under the Creative Commons Attribution 4.0 International License available at https://creativecommons.org/licenses/by/4.0/legalcode.

This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

Equipment facts are reorganized into JSON, with normalized names, units,
edition mappings, links and original merchant metadata. Include these notices
when distributing the data or integrating it into the public site.

## Packs and adventuring supplies

    python -m catalog --pack explorers_pack
    python -m catalog --pack priests_pack --edition 2014
    python -m catalog --category tool
    python -m catalog --category spellcasting
    python -m catalog --merchant general_goods

Each pack has a components map for each edition. A positive integer means
that many sale lots. One bag of ball bearings counts once. The loader rejects
unknown, cross-edition and nested pack references. Pack prices are explicit.
A missing component price makes the total unknown. Records with no individual
sale price in this increment are marked unavailable in that edition.
The 2014 rope in packs is hempen. Book of lore uses the standard book price.
Generic scrolls are pricing entries pending specific spell selection.

To estimate how many full packs a merchant could assemble, pass available
quantities by item ID to quote_pack(items, "explorers_pack").buildable(stock).
Use nonnegative lot counts from one merchant. This preview does not reserve
or consume stock. Preassembled stock is separate. Never add component costs
to the listed price. Any eventual assembly transaction must update inventory
atomically. No changes to the deployed storefront in this increment.

## Provisions

    python -m catalog --category provision
    python -m catalog --merchant tavern --edition 2014
    python -m catalog --merchant general_goods --category provision

Read Rules and Unit together. A modest meal costs 10 cp per meal in 2024.
The 2014 price of 30 cp covers a day of meals. Common wine changes from
a pitcher to a bottle. The default list includes three 2014 fallback items
(ale by the gallon, meat and banquets). A banquet is priced per guest.

Inn and tavern meal quantities count portions available for sale. Merchant
assignments are campaign defaults. Lodging, spoilage and ingredient use
are outside this data set. Packs still use the original day of rations.

## Trade goods

    python -m catalog --tag trade_good
    python -m catalog --tag trade_good --edition 2014
    python -m catalog --tag trade_good --category animal
    python -m catalog --tag trade_good --merchant jeweler

The trade_good tag spans commodities and livestock. Use --category trade_good
for commodities alone. Each animal has one catalog ID and is sold by the head.
Merchant assignments are editable campaign defaults.

The 2014 Basic Rules (Equipment) and the 2024 Dungeon Master's Guide
(Chapter 7, Treasure) give the same prices per lot. For 2 cp, flour comes
in a 1 lb lot in 2014 and a 2 lb lot in 2024. Silk costs 10 gp per square
yard in 2014 and per pound in 2024. Weight is unspecified for animals
and textiles sold by area. Store quantities count lots, so three 2024
flour lots weigh 6 lb and cost 6 cp.

## Animals, tack and vehicles

    python -m catalog --merchant stable
    python -m catalog --tag companion
    python -m catalog --tag draft
    python -m catalog --tag tack --merchant saddler
    python -m catalog --tag barding
    python -m catalog --category vehicle

Animal roles are independent of merchant eligibility. The mastiff can be
a mount, working animal or companion. The ox retains its livestock ID and
trade_good tag. A companion tag implies neither stabling nor magical status.
Availability and merchant choices are campaign defaults. No care services,
animal training or hauling calculations are included.

Donkeys, pack saddles, saddlebags and standalone bits and bridles use
2014 fallback. A 2024 saddle includes its fittings. No additional purchase
is required. Feed is sold by the day. Barding is gear linked to its base
armor by base_item_id. Prices and weights are stored per edition and tested
against the armor table. Shields are excluded. Animal carrying capacities
are never used as body weights.

## Gemstones and jewelry

    python -m catalog --category gem
    python -m catalog --category jewelry --tag art_object
    python -m catalog --merchant jeweler
    python -m catalog --item platinum_bracelet --edition 2014
    python -m catalog --item platinum_bracelet --edition 2024

The treasure tag covers 52 loose gemstones and 15 finished ornaments from
the Dungeon Master's Guide treasure tables in each edition. The existing
signet ring remains ordinary equipment. A jeweler can also carry precious
metals under trade_good. Availability and appearance details are campaign
defaults. Weights are unspecified.

Prices are per stone or finished piece. Materials describe the setting and
stones. Selling a circlet leaves loose aquamarine stock unchanged. The
platinum bracelet uses sapphire in 2014 and emerald in 2024. The ornate gold
bracelet gains jewels in 2024.

Gem prices describe typical treasure specimens. A diamond lists at 5,000 gp.
A shop's asking_cp can change the sale price. This does not establish an
appraised value for spell components or provide smaller denominations.

## Magic inventory

    python -m catalog --tag potion
    python -m catalog --tag named_scroll
    python -m catalog --tag permanent
    python -m catalog --item war_pick_plus_2
    python -m catalog.export

The built-in loader expands magic families in magic.py after reading JSON.
Scroll templates 0 through 9 support level lookups. Shops draw from four
named examples per level instead. Enhanced weapons and armor retain their
base item links, stats and edition coverage. Firearms are excluded.

2024 prices follow the DMG rarity table, adding base gear prices to
enhancements. Potions use half value and scrolls use twice the scribing cost.
2014 uses these same pricing conventions as a house rule with legacy rarities.
Magic entries are shopping references. Refer to the rules for full effects,
casting restrictions, charges and use. The catalog does not resolve spells.

The export contains selected fields for the seven shop types in the browser.
The DM ledger saves a snapshot of each new shop. Regenerating stock.js
leaves existing saves untouched. Store generation and pricing choices are
campaign defaults. No automatic restocking or service generation yet.
