"""Static and dynamic adjacency descriptors."""

from dataclasses import dataclass

from qmg.domain.enums import (
    AdjacencyModifierKind,
    AdjacencyPurpose,
    Team,
)
from qmg.domain.ids import CardId, CountryId, SpaceId, StraitId


@dataclass(frozen=True, slots=True)
class SpacePair:
    """An unordered pair of distinct board spaces."""

    first_space_id: SpaceId
    second_space_id: SpaceId

    def __post_init__(self) -> None:
        """Validate and normalize the endpoint order."""

        if not self.first_space_id:
            raise ValueError("first space id must not be empty")

        if not self.second_space_id:
            raise ValueError("second space id must not be empty")

        if self.first_space_id == self.second_space_id:
            raise ValueError("a connection must join two distinct spaces")

        if str(self.first_space_id) > str(self.second_space_id):
            first_space_id = self.second_space_id
            second_space_id = self.first_space_id

            object.__setattr__(
                self,
                "first_space_id",
                first_space_id,
            )
            object.__setattr__(
                self,
                "second_space_id",
                second_space_id,
            )

    def contains(self, space_id: SpaceId) -> bool:
        """Return whether the pair contains a space."""

        return space_id in {
            self.first_space_id,
            self.second_space_id,
        }

    def other(self, space_id: SpaceId) -> SpaceId:
        """Return the opposite endpoint of the pair."""

        if space_id == self.first_space_id:
            return self.second_space_id

        if space_id == self.second_space_id:
            return self.first_space_id

        raise ValueError(f"space {space_id} is not part of this connection")


@dataclass(frozen=True, slots=True)
class StraitDefinition:
    """Static map information for one strait."""

    id: StraitId
    sea_spaces: SpacePair
    controlling_land_space_id: SpaceId

    def __post_init__(self) -> None:
        """Validate the static strait definition."""

        if not self.id:
            raise ValueError("strait id must not be empty")

        if not self.controlling_land_space_id:
            raise ValueError("controlling land space id must not be empty")

        if self.sea_spaces.contains(self.controlling_land_space_id):
            raise ValueError(
                "a strait controlling space must differ from its sea spaces"
            )


@dataclass(frozen=True, slots=True)
class AdjacencyModifier:
    """A temporary card-generated change to adjacency.

    When both country and team scopes are present, both conditions must match.
    A value of None means that no restriction exists for that scope.
    """

    source_card_id: CardId
    spaces: SpacePair
    kind: AdjacencyModifierKind
    purposes: frozenset[AdjacencyPurpose]
    allowed_teams: frozenset[Team] | None = None
    allowed_countries: frozenset[CountryId] | None = None

    def __post_init__(self) -> None:
        """Validate the modifier scope."""

        if not self.source_card_id:
            raise ValueError("source card id must not be empty")

        if not self.purposes:
            raise ValueError(
                "adjacency modifier must apply to at least one purpose"
            )

        if self.allowed_teams is not None and not self.allowed_teams:
            raise ValueError(
                "allowed teams must be non-empty or None"
            )

        if (
            self.allowed_countries is not None
            and not self.allowed_countries
        ):
            raise ValueError(
                "allowed countries must be non-empty or None"
            )

    def applies_to(
        self,
        *,
        country_id: CountryId,
        team: Team,
        purpose: AdjacencyPurpose,
    ) -> bool:
        """Return whether the modifier applies to one adjacency query."""

        if purpose not in self.purposes:
            return False

        if (
            self.allowed_teams is not None
            and team not in self.allowed_teams
        ):
            return False

        if (
            self.allowed_countries is not None
            and country_id not in self.allowed_countries
        ):
            return False

        return True