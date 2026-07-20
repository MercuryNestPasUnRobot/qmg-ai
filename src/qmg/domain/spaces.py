"""Static board-space and map definitions."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from qmg.domain.enums import SpaceType
from qmg.domain.ids import SpaceId


@dataclass(frozen=True, slots=True)
class SpaceDefinition:
    """Static properties printed on one board space."""

    id: SpaceId
    name: str
    space_type: SpaceType
    is_printed_supply_space: bool = False

    def __post_init__(self) -> None:
        """Validate and normalize the space definition."""

        if not self.id:
            raise ValueError("space id must not be empty")

        normalized_name = self.name.strip()

        if not normalized_name:
            raise ValueError("space name must not be empty")

        object.__setattr__(self, "name", normalized_name)


@dataclass(frozen=True, slots=True)
class MapDefinition:
    """Static spaces and unconditional adjacency of a game board.

    Strait connections are deliberately excluded because whether a strait is
    open depends on the current game state and the team using the connection.
    """

    spaces: Mapping[SpaceId, SpaceDefinition]
    ordinary_adjacency: Mapping[SpaceId, frozenset[SpaceId]]

    
    def __post_init__(self) -> None:
        """Validate and freeze the map definition."""

        spaces = dict(self.spaces)

        if not spaces:
            raise ValueError("map must contain at least one space")

        for space_id, definition in spaces.items():
            if definition.id != space_id:
                raise ValueError(
                    f"space mapping key {space_id} does not match "
                    f"definition id {definition.id}"
                )

        adjacency: dict[SpaceId, frozenset[SpaceId]] = {
            space_id: frozenset(neighbors)
            for space_id, neighbors in self.ordinary_adjacency.items()
        }

        for source_id in adjacency:
            if source_id not in spaces:
                raise ValueError(
                    f"ordinary adjacency has unknown source space {source_id}"
                )

        for space_id in spaces:
            adjacency.setdefault(space_id, frozenset())

        for source_id, neighbors in adjacency.items():
            if source_id in neighbors:
                raise ValueError(
                    f"space {source_id} cannot be adjacent to itself"
                )

            for target_id in neighbors:
                if target_id not in spaces:
                    raise ValueError(
                        f"ordinary adjacency from {source_id} references "
                        f"unknown space {target_id}"
                    )

                if source_id not in adjacency[target_id]:
                    raise ValueError(
                        "ordinary adjacency must be symmetric between "
                        f"{source_id} and {target_id}"
                    )

        object.__setattr__(
            self,
            "spaces",
            MappingProxyType(spaces),
        )
        object.__setattr__(
            self,
            "ordinary_adjacency",
            MappingProxyType(adjacency),
        )

    def space(self, space_id: SpaceId) -> SpaceDefinition:
        """Return the definition of one space."""

        return self.spaces[space_id]

    def neighbors(self, space_id: SpaceId) -> frozenset[SpaceId]:
        """Return unconditional neighbors of one space."""

        return self.ordinary_adjacency[space_id]

    def are_ordinarily_adjacent(
        self,
        first_space_id: SpaceId,
        second_space_id: SpaceId,
    ) -> bool:
        """Return whether two spaces share an unconditional map connection."""

        return second_space_id in self.ordinary_adjacency[first_space_id]