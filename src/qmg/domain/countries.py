"""Country identifiers and static country definitions."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from qmg.domain.enums import PieceType, Team
from qmg.domain.ids import CountryId, SpaceId


GERMANY = CountryId("germany")
JAPAN = CountryId("japan")
ITALY = CountryId("italy")
UNITED_KINGDOM = CountryId("united_kingdom")
SOVIET_UNION = CountryId("soviet_union")
UNITED_STATES = CountryId("united_states")

FRANCE = CountryId("france")
CHINA = CountryId("china")


@dataclass(frozen=True, slots=True)
class CountryDefinition:
    """Static properties of a country within a ruleset.

    This object describes what a country is. It does not contain mutable
    match information such as pieces currently on the board or cards in hand.
    """

    id: CountryId
    team: Team
    initial_home_space_id: SpaceId
    turn_country_id: CountryId
    deck_country_id: CountryId | None
    piece_limits: Mapping[PieceType, int]

    def __post_init__(self) -> None:
        """Validate and freeze the piece-limit mapping."""

        if not self.id:
            raise ValueError("country id must not be empty")

        if not self.initial_home_space_id:
            raise ValueError("initial home space id must not be empty")

        if not self.turn_country_id:
            raise ValueError("turn country id must not be empty")

        limits = dict(self.piece_limits)

        for piece_type, limit in limits.items():
            if limit < 0:
                raise ValueError(
                    f"piece limit for {piece_type} must be non-negative"
                )

        object.__setattr__(
            self,
            "piece_limits",
            MappingProxyType(limits),
        )

    @property
    def has_own_turn(self) -> bool:
        """Return whether this country receives its own turn."""

        return self.turn_country_id == self.id

    @property
    def has_own_deck(self) -> bool:
        """Return whether this country owns a separate deck."""

        return self.deck_country_id == self.id

    def piece_limit(self, piece_type: PieceType) -> int:
        """Return the available piece count for one piece type."""

        return self.piece_limits.get(piece_type, 0)


BASE_COUNTRIES: Mapping[CountryId, CountryDefinition] = MappingProxyType(
    {
        GERMANY: CountryDefinition(
            id=GERMANY,
            team=Team.AXIS,
            initial_home_space_id=SpaceId("germany"),
            turn_country_id=GERMANY,
            deck_country_id=GERMANY,
            piece_limits={
                PieceType.ARMY: 7,
                PieceType.NAVY: 3,
            },
        ),
        JAPAN: CountryDefinition(
            id=JAPAN,
            team=Team.AXIS,
            initial_home_space_id=SpaceId("japan"),
            turn_country_id=JAPAN,
            deck_country_id=JAPAN,
            piece_limits={
                PieceType.ARMY: 5,
                PieceType.NAVY: 5,
            },
        ),
        ITALY: CountryDefinition(
            id=ITALY,
            team=Team.AXIS,
            initial_home_space_id=SpaceId("italy"),
            turn_country_id=ITALY,
            deck_country_id=ITALY,
            piece_limits={
                PieceType.ARMY: 4,
                PieceType.NAVY: 3,
            },
        ),
        UNITED_KINGDOM: CountryDefinition(
            id=UNITED_KINGDOM,
            team=Team.ALLIES,
            initial_home_space_id=SpaceId("united_kingdom"),
            turn_country_id=UNITED_KINGDOM,
            deck_country_id=UNITED_KINGDOM,
            piece_limits={
                PieceType.ARMY: 5,
                PieceType.NAVY: 5,
            },
        ),
        SOVIET_UNION: CountryDefinition(
            id=SOVIET_UNION,
            team=Team.ALLIES,
            initial_home_space_id=SpaceId("moscow"),
            turn_country_id=SOVIET_UNION,
            deck_country_id=SOVIET_UNION,
            piece_limits={
                PieceType.ARMY: 7,
                PieceType.NAVY: 1,
            },
        ),
        UNITED_STATES: CountryDefinition(
            id=UNITED_STATES,
            team=Team.ALLIES,
            initial_home_space_id=SpaceId("eastern_united_states"),
            turn_country_id=UNITED_STATES,
            deck_country_id=UNITED_STATES,
            piece_limits={
                PieceType.ARMY: 5,
                PieceType.NAVY: 6,
            },
        ),
    }
)