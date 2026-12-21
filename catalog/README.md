# Catalog model · v0.2.0 development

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
The browser prototype still uses its own starter data.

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
