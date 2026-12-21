# Catalog model · v0.2.0 development

Run from the repository root with Python 3.10+ in a virtual environment.

    python -m pip install -r catalog/requirements.txt
    python -m unittest catalog.test_model -v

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
