"""Static card definitions."""

from dataclasses import dataclass

from qmg.domain.enums import CardType
from qmg.domain.ids import CardId, CountryId


@dataclass(frozen=True,slots=True)
class CardDefinition:
    """Static properties shared by a card definition.

    A card definition describes what a card is. It does not contain mutable
    match information such as whether the card is in a hand, discard pile,
    draw deck, or on the table.
    """

    id: CardId
    name: str
    country_id: CountryId
    card_type: CardType
    rules_text: str = ""
    effect_key: str | None = None

    def __post_init__(self) -> None:
        """Validate and normalize textual fields."""

        normalized_name = self.name.strip()

        if not normalized_name:
            raise ValueError("card name must not be empty")

        if not self.id:
            raise ValueError("card id must not be empty")
        
        if not self.country_id:
            raise ValueError("card country id must not be empty")

        normalized_rules_text = self.rules_text.strip()

        normalized_effect_key: str | None = None

        if self.effect_key is not None:
            normalized_effect_key = self.effect_key.strip()

            if not normalized_effect_key:
                raise ValueError(
                    "card effect key must not be empty when provided"
                )

        object.__setattr__(self, "name", normalized_name)
        object.__setattr__(self, "rules_text", normalized_rules_text)
        object.__setattr__(self, "effect_key", normalized_effect_key)