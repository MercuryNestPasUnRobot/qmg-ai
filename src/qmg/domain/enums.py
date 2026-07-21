"""Closed vocabularies used by the domain model."""

from enum import Enum, unique


class StringEnum(str, Enum):
    """Enum with stable string values for logs and serialization."""

    def __str__(self) -> str:
        return str(self.value)


@unique
class Team(StringEnum):
    AXIS = "axis"
    ALLIES = "allies"


@unique
class SpaceType(StringEnum):
    LAND = "land"
    SEA = "sea"


@unique
class PieceType(StringEnum):
    ARMY = "army"
    NAVY = "navy"
    AIR_FORCE = "air_force"


@unique
class CardType(StringEnum):
    BUILD_ARMY = "build_army"
    BUILD_NAVY = "build_navy"
    LAND_BATTLE = "land_battle"
    SEA_BATTLE = "sea_battle"
    ECONOMIC_WARFARE = "economic_warfare"
    EVENT = "event"
    RESPONSE = "response"
    STATUS = "status"
    AIR_POWER = "air_power"
    BOLSTER = "bolster"


@unique
class TurnStep(StringEnum):
    PLAY = "play"
    AIR = "air"
    SUPPLY = "supply"
    VICTORY = "victory"
    DISCARD = "discard"
    DRAW = "draw"


@unique
class AdjacencyPurpose(StringEnum):
    """Rule context in which adjacency is being queried."""

    BUILD = "build"
    BATTLE = "battle"
    SUPPLY = "supply"
    PORT = "port"
    AIR = "air"


@unique
class AdjacencyModifierKind(StringEnum):
    """Whether a modifier adds or suppresses a connection."""

    ADD = "add"
    REMOVE = "remove"
    