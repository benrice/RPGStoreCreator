"""Catalog definitions and DM-only campaign data. Amounts are integer copper."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

Key = Annotated[str, Field(pattern=r'^[a-z0-9][a-z0-9_-]*$')]
Text = Annotated[str, Field(min_length=1)]
Count = Annotated[int, Field(strict=True, ge=0)]
Positive = Annotated[int, Field(strict=True, gt=0)]
Edition = Literal['2014', '2024']
Category = Literal['weapon', 'armor', 'ammunition', 'gear', 'tool', 'spellcasting',
                   'consumable', 'scroll', 'wondrous', 'jewelry', 'implement',
                   'clothing', 'provision', 'gem', 'art', 'trade_good', 'animal',
                   'vehicle', 'property', 'other']


class Model(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class Source(Model):
    title: Text
    kind: Literal['official', 'homebrew', 'third_party']
    url: HttpUrl | None = None
    reference: Text | None = None


class Magic(Model):
    kind: Literal['armor', 'potion', 'ring', 'rod', 'scroll', 'staff', 'wand',
                  'weapon', 'wondrous', 'other']
    rarity: Literal['common', 'uncommon', 'rare', 'very_rare', 'legendary', 'artifact', 'varies']
    requires_attunement: bool = False
    prerequisite: Text | None = None
    max_charges: Positive | None = None
    recharge: Text | None = None
    effects: list[Text] = []
    dm_curse: Text | None = None


class Weapon(Model):
    weapon_class: Literal['simple', 'martial']
    range_type: Literal['melee', 'ranged']
    damage: Text
    damage_type: Text
    properties: list[Text] = []
    versatile_damage: Text | None = None
    mastery: Text | None = None
    range_ft: tuple[Positive, Positive] | None = None
    attack_bonus: int = 0
    damage_bonus: int = 0


class Armor(Model):
    base_ac: Count | None = None
    ac_bonus: int = 0
    dexterity: Literal['full', 'capped', 'none'] = 'none'
    dex_cap: int | None = None
    strength_required: Count | None = None
    stealth_disadvantage: bool = False


class Effect(Model):
    activation: Text | None = None
    duration: Text | None = None
    effect: Text | None = None
    uses: Positive | None = None
    spell_id: Key | None = None
    spell_level: Annotated[int, Field(ge=0, le=9)] | None = None
    save_dc: Positive | None = None
    spell_attack_bonus: int | None = None


class Supply(Model):
    availability: Literal['ubiquitous', 'common', 'limited', 'scarce',
                          'exceptional', 'unique', 'unavailable'] = 'common'
    merchant_types: list[Key] = []
    minimum_size: Literal['village', 'town', 'city'] | None = None
    tradeable: bool = True
    restockable: bool = True
    interval_days: Positive | None = None
    probability: Annotated[float, Field(ge=0, le=1)] | None = None


class Definition(Model):
    """Each edition stores a complete definition. No implicit field merging."""
    components: dict[Key, Positive] = Field(default_factory=dict)
    tool_ability: Literal["strength", "dexterity", "constitution", "intelligence",
                          "wisdom", "charisma"] | None = None
    category: Category
    subcategory: Key
    sources: list[Source] = Field(min_length=1)
    description: str = ''
    base_value_cp: Count | None = None
    weight_lb: Annotated[float, Field(ge=0, allow_inf_nan=False)] | None = None
    materials: list[Text] = []
    unit: Key = 'each'
    units_per_package: Positive = 1
    consumable: bool = False
    stackable: bool = False
    magic: Magic | None = None
    weapon: Weapon | None = None
    armor: Armor | None = None
    effect: Effect | None = None
    supply: Supply = Field(default_factory=Supply)


class Item(Model):
    id: Key
    name: Text
    tags: list[Key] = []
    base_item_id: Key | None = None
    active: bool = True
    editions: dict[Edition, Definition] = Field(min_length=1)

    def resolve(self, preferred: Edition = '2024') -> Definition:
        return self.editions.get(preferred) or next(iter(self.editions.values()))


class Instance(Model):
    id: Key
    custom_name: Text | None = None
    identified: bool | None = None
    remaining_charges: Count | None = None
    dm_notes: str = ''
    provenance: str = ''


class Stock(Model):
    """One shop lot. A named object occupies a lot of its own."""
    shop_id: Key
    item_id: Key
    quantity: Count
    condition: Literal['new', 'good', 'worn', 'damaged', 'broken'] = 'new'
    asking_cp: Count | None = None
    offer_cp: Count | None = None
    target_quantity: Count | None = None
    last_restock_day: Count | None = None
    instance: Instance | None = None

    @model_validator(mode='after')
    def single_object(self):
        if self.instance and self.quantity > 1:
            raise ValueError('An individual object cannot represent multiple units')
        return self


class Service(Model):
    id: Key
    name: Text
    unit: Key = 'per_item'
    base_fee_cp: Count | None = None
    sources: list[Source] = []
    description: str = ''


class Provider(Model):
    """A settlement NPC. A resident specialist may serve several shops."""
    id: Key
    name: Text
    service_ids: list[Key] = []


class Shop(Model):
    id: Key
    kind: Key
    keeper_id: Key


class Offering(Model):
    shop_id: Key
    service_id: Key
    provider_id: Key
    fee_cp: Count
    turnaround_minutes: Count
    categories: list[Category] = []  # Empty means no category restriction.
    available: bool = True


class Settlement(Model):
    id: Key
    size: Literal['village', 'town', 'city']
    providers: list[Provider]
    shops: list[Shop]
    offerings: list[Offering] = []

    def access(self, offer: Offering) -> str:
        shop = next(s for s in self.shops if s.id == offer.shop_id)
        return 'in_house' if shop.keeper_id == offer.provider_id else 'referral'


def by_id(records):
    result = {r.id: r for r in records}
    if len(result) != len(records):
        raise ValueError('Duplicate ID')
    return result


class Market(Model):
    items: list[Item]
    services: list[Service]
    settlements: list[Settlement]
    stock: list[Stock] = []

    @model_validator(mode='after')
    def references(self):
        items, services = by_id(self.items), by_id(self.services)
        by_id(self.settlements)
        for item in self.items:
            for edition, definition in item.editions.items():
                for key in definition.components:
                    if key not in items or edition not in items[key].editions:
                        raise ValueError(f"{item.id} needs {key} in {edition}")
                    if items[key].editions[edition].components:
                        raise ValueError(f"Nested packs are unsupported: {item.id} -> {key}")
            seen = {item.id}
            parent = item.base_item_id
            while parent:
                if parent in seen or parent not in items:
                    raise ValueError('Circular or missing base item')
                seen.add(parent)
                parent = items[parent].base_item_id
        shops = by_id([s for town in self.settlements for s in town.shops])
        by_id([lot.instance for lot in self.stock if lot.instance])
        for lot in self.stock:
            if lot.shop_id not in shops or lot.item_id not in items:
                raise ValueError('Stock requires an existing shop and physical item')
        for town in self.settlements:
            people, local = by_id(town.providers), by_id(town.shops)
            for person in town.providers:
                if set(person.service_ids) - services.keys():
                    raise ValueError('Unknown provider service')
            for shop in town.shops:
                if shop.keeper_id not in people:
                    raise ValueError('Missing local shopkeeper')
            for offer in town.offerings:
                person = people.get(offer.provider_id)
                if offer.shop_id not in local or not person or offer.service_id not in person.service_ids:
                    raise ValueError('Offering requires a local shop and qualified local provider')
        return self
