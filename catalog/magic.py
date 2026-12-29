"""Expand shared magic families into normal catalog items at load time."""
from .model import Definition, Item, Magic, Source, Supply

RARITY = ("common", "uncommon", "rare", "very_rare", "legendary")
VALUE_GP = (100, 400, 4000, 40000, 200000)
SCROLL_GP = (30, 50, 200, 300, 2000, 3000, 20000, 25000, 30000, 100000)
SPELLS = (
    "Light|Mage Hand|Fire Bolt|Guidance",
    "Shield|Cure Wounds|Detect Magic|Feather Fall",
    "Misty Step|Invisibility|Lesser Restoration|Knock",
    "Counterspell|Fireball|Fly|Dispel Magic",
    "Dimension Door|Polymorph|Greater Invisibility|Banishment",
    "Wall of Force|Hold Monster|Cone of Cold|Mass Cure Wounds",
    "Heal|Disintegrate|Chain Lightning|True Seeing",
    "Teleport|Regenerate|Finger of Death|Fire Storm",
    "Mind Blank|Sunburst|Power Word Stun|Maze",
    "Wish|Meteor Swarm|Time Stop|Power Word Kill",
)
POTIONS = {
    "Climbing": 0, "Growth": 1, "Water Breathing": 1,
    "Heroism": 2, "Gaseous Form": 2, "Invulnerability": 2,
    "Diminution": 2, "Invisibility": 2, "Mind Reading": 2,
    "Flying": 3, "Speed": 3, "Vitality": 3, "Longevity": 3,
}
# Name, kind, rarity index, attunement. These are shopping hints, not spell rules.
RELICS = (
    ("Bag of Holding", "wondrous", 1, False),
    ("Immovable Rod", "rod", 1, False),
    ("Cloak of Protection", "wondrous", 1, True),
    ("Boots of Elvenkind", "wondrous", 1, False),
    ("Goggles of Night", "wondrous", 1, False),
    ("Gauntlets of Ogre Power", "wondrous", 1, True),
    ("Wand of Magic Missiles", "wand", 1, False),
    ("Pearl of Power", "wondrous", 1, True),
    ("Ring of Protection", "ring", 2, True),
    ("Ring of Spell Storing", "ring", 2, True),
    ("Ring of Evasion", "ring", 2, True),
    ("Wand of Fireballs", "wand", 2, True),
    ("Boots of Speed", "wondrous", 2, True),
    ("Bracers of Defense", "wondrous", 2, True),
    ("Cloak of Displacement", "wondrous", 2, True),
    ("Portable Hole", "wondrous", 2, False),
    ("Belt of Hill Giant Strength", "wondrous", 2, True),
    ("Staff of Power", "staff", 3, True),
    ("Ring of Regeneration", "ring", 3, True),
    ("Carpet of Flying", "wondrous", 3, False),
    ("Belt of Fire Giant Strength", "wondrous", 3, True),
    ("Robe of Stars", "wondrous", 3, True),
    ("Ring of Invisibility", "ring", 4, True),
    ("Staff of the Magi", "staff", 4, True),
    ("Cloak of Invisibility", "wondrous", 4, True),
)


def slug(name):
    return name.lower().replace(" ", "_")


def definition(year, kind, rank, **kwargs):
    page = "basic-rules-2014/magic-items" if year == "2014" else "br-2024/magic-items-a-z"
    sources = [Source(title=f"Basic Rules {year}", kind="official",
                      url=f"https://www.dndbeyond.com/sources/dnd/{page}",
                      reference="Spell Scroll" if kind == "scroll" else "Magic Items")]
    if year == "2014":
        sources.append(Source(title="Market Ledger campaign prices", kind="homebrew",
                              reference="Use 2024 pricing conventions for legacy purchases"))
    else:
        sources.append(Source(title="Dungeon Master's Guide (2024)", kind="official",
                              url="https://roll20.net/compendium/dnd5e/Rules%3AMagic%20Items?expansion=33359",
                              reference="Magic Item Rarity and Value"))
    category = {"potion": "consumable", "ring": "jewelry", "staff": "implement",
                "wand": "implement", "rod": "implement"}.get(kind, kind)
    merchants = ["magic", "alchemist"] if kind == "potion" else ["magic"]
    return Definition(category=category, subcategory=kind, sources=sources,
                      base_value_cp=VALUE_GP[rank] * (50 if kind == "potion" else 100),
                      magic=Magic(kind=kind, rarity=RARITY[rank]),
                      supply=Supply(merchant_types=merchants,
                                    availability=("common", "limited", "scarce", "exceptional", "exceptional")[rank]),
                      **kwargs)


def scroll(year, level, spell=None):
    rank = (0, 0, 1, 1, 2, 2, 3, 3, 3, 4)[level]
    dc = (13, 13, 13, 15, 15, 17, 17, 18, 18, 19)[level]
    row = definition(year, "scroll", rank, consumable=True,
                     effect=dict(uses=1, spell_level=level, save_dc=dc,
                                 spell_attack_bonus=dc - 8, spell_id=slug(spell) if spell else None))
    row.subcategory = "spell_scroll"
    row.base_value_cp = SCROLL_GP[level] * 100
    row.sources.append(Source(title="Basic Rules 2024", kind="official",
                              url="https://www.dndbeyond.com/sources/dnd/br-2024/equipment",
                              reference="Spell Scroll Costs (pricing basis)"))
    return row


def expand_magic(items):
    """Keep the original healing and scroll IDs. Derive gear from its own edition."""
    base = {i.id: i for i in items}
    years = ("2014", "2024")
    base["potion_of_healing"].tags.extend(["magic", "potion"])
    for level, choices in enumerate(SPELLS):
        key = f"spell_scroll_{level}"
        if level < 2:
            template = base[key]
            template.tags.extend(["magic", "scroll_template"])
            template.editions["2014"] = scroll("2014", level)
            template.editions["2024"].effect = scroll("2024", level).effect
        else:
            yield Item(id=key, name=f"Spell Scroll {level}", tags=["magic", "scroll_template"],
                       editions={y: scroll(y, level) for y in years})
        for spell in choices.split("|"):
            yield Item(id=f"scroll_of_{slug(spell)}", name=f"Scroll of {spell}",
                       tags=["magic", "named_scroll"], base_item_id=key,
                       editions={y: scroll(y, level, spell) for y in years})

    potions = {name: (rank, "") for name, rank in POTIONS.items()}
    for rank, (name, hp) in enumerate(zip(("Greater", "Superior", "Supreme"),
                                          ("4d4 + 4", "8d4 + 8", "10d4 + 20")), 1):
        potions[name + " Healing"] = (rank, hp + " HP")
    for damage in "Acid Cold Fire Force Lightning Necrotic Poison Psychic Radiant Thunder".split():
        potions[damage + " Resistance"] = (1, f"Resist {damage.lower()} damage for 1 hour")
    for giant, rank, score in zip("Hill Frost Stone Fire Cloud Storm".split(),
                                  (1, 2, 2, 2, 3, 4), (21, 23, 23, 25, 27, 29)):
        potions[giant + " Giant Strength"] = (rank, f"Strength {score} for 1 hour if higher")
    for name, (rank, effect) in potions.items():
        editions = {}
        for year in years:
            tier = 3 if year == "2014" and name == "Invisibility" else rank
            editions[year] = definition(year, "potion", tier, consumable=True, stackable=True,
                                        effect=dict(uses=1, effect=effect or name,
                                                    activation="action" if year == "2014" else "bonus_action"))
        yield Item(id="potion_of_" + slug(name), name="Potion of " + name,
                   tags=["magic", "potion"], editions=editions)

    for name, kind, rank, attune in RELICS:
        editions = {}
        for year in years:
            row = definition(year, kind, rank)
            row.magic.requires_attunement = attune
            if name in ("Pearl of Power", "Wand of Fireballs"):
                row.magic.prerequisite = "Spellcaster"
            if kind == "staff":
                row.magic.prerequisite = "Sorcerer, Warlock, or Wizard"
            editions[year] = row
        yield Item(id=slug(name), name=name, tags=["magic", "permanent"], editions=editions)

    for item in base.values():
        kind = item.resolve().category
        if kind not in ("weapon", "armor") or item.resolve().magic or "firearm" in item.tags:
            continue
        for bonus in range(1, 4):
            rank = bonus + int(kind == "armor" and item.id != "shield")
            editions = {}
            for year, original in item.editions.items():
                row = definition(year, kind, rank, weapon=original.weapon and original.weapon.model_copy(),
                                 armor=original.armor and original.armor.model_copy(), weight_lb=original.weight_lb)
                row.subcategory = original.subcategory
                row.base_value_cp += original.base_value_cp
                row.sources.extend(original.sources)
                if row.weapon:
                    row.weapon.attack_bonus = row.weapon.damage_bonus = bonus
                else:
                    row.armor.ac_bonus += bonus
                editions[year] = row
            yield Item(id=f"{item.id}_plus_{bonus}", base_item_id=item.id, name=f"{item.name} +{bonus}",
                       tags=["magic", "permanent", "enhanced"], editions=editions)

    for name, key, rank, bonus, hint in (
        ("Mace of Disruption", "mace", 2, 0, "Radiant damage against Fiends and Undead"),
        ("Flame Tongue Longsword", "longsword", 2, 0, "Ignite the blade for extra fire damage"),
        ("Frost Brand Greatsword", "greatsword", 3, 0, "Cold damage and fire resistance"),
        ("Holy Avenger Longsword", "longsword", 4, 3, "Radiant damage against Fiends and Undead"),
    ):
        editions = {}
        for year, original in base[key].editions.items():
            row = definition(year, "weapon", rank, weapon=original.weapon.model_copy(),
                             weight_lb=original.weight_lb, description=hint)
            row.magic.requires_attunement = True
            if key == "longsword" and rank == 4:
                row.magic.prerequisite = "Paladin"
            row.weapon.attack_bonus = row.weapon.damage_bonus = bonus
            row.base_value_cp += original.base_value_cp
            row.sources.extend(original.sources)
            editions[year] = row
        yield Item(id=slug(name), name=name, base_item_id=key,
                   tags=["magic", "permanent"], editions=editions)
