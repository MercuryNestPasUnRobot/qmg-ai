"""Public domain API."""

from qmg.domain.countries import (
    BASE_COUNTRIES,
    CHINA,
    FRANCE,
    GERMANY,
    ITALY,
    JAPAN,
    SOVIET_UNION,
    UNITED_KINGDOM,
    UNITED_STATES,
    CountryDefinition,
)
from qmg.domain.enums import (
    AdjacencyModifierKind,
    AdjacencyPurpose,
    CardType,
    PieceType,
    SpaceType,
    Team,
    TurnStep,
)
from qmg.domain.ids import (
    CardId,
    CountryId,
    RulesetId,
    SpaceId,
    StraitId,
)
from qmg.domain.spaces import MapDefinition, SpaceDefinition

from qmg.domain.connections import (
    AdjacencyModifier,
    SpacePair,
    StraitDefinition,
)

from qmg.domain.pieces import BoardState, PiecePlacement

from qmg.domain.cards import CardDefinition

from qmg.domain.state import CountryCardState, GameState

__all__ = (
    "BASE_COUNTRIES",
    "CHINA",
    "FRANCE",
    "GERMANY",
    "ITALY",
    "JAPAN",
    "SOVIET_UNION",
    "UNITED_KINGDOM",
    "UNITED_STATES",
    "CountryDefinition",
    "CardId",
    "CardType",
    "CountryId",
    "PieceType",
    "RulesetId",
    "SpaceId",
    "SpaceType",
    "Team",
    "TurnStep",
    "MapDefinition",
    "SpaceDefinition",
    "AdjacencyModifier",
    "AdjacencyModifierKind",
    "AdjacencyPurpose",
    "SpacePair",
    "StraitDefinition",
    "StraitId",
    "BoardState",
    "PiecePlacement",
    "CardDefinition",
    "CountryCardState",
    "GameState",
)
