"""Resolve effective adjacency under the current game state."""

from collections.abc import Iterable, Mapping

from qmg.domain import (
    AdjacencyModifier,
    AdjacencyModifierKind,
    AdjacencyPurpose,
    BoardState,
    CountryDefinition,
    CountryId,
    MapDefinition,
    PieceType,
    SpaceId,
    SpacePair,
    StraitDefinition,
    Team,
)


def _team_for_country(
    country_id: CountryId,
    country_definitions: Mapping[CountryId, CountryDefinition],
) -> Team:
    """Return a country's team or reject an unknown country."""

    try:
        return country_definitions[country_id].team
    except KeyError as error:
        raise ValueError(f"unknown country {country_id}") from error


def is_strait_open_for_team(
    *,
    strait: StraitDefinition,
    board: BoardState,
    country_definitions: Mapping[CountryId, CountryDefinition],
    team: Team,
) -> bool:
    """Return whether one strait is currently open to a team.

    A strait is open to the Axis when an Axis Army occupies its controlling
    land space. Otherwise, it is open to the Allies.
    """

    axis_army_controls_strait = any(
        placement.piece_type is PieceType.ARMY
        and _team_for_country(
            placement.country_id,
            country_definitions,
        )
        is Team.AXIS
        for placement in board.pieces_at(
            strait.controlling_land_space_id
        )
    )

    if team is Team.AXIS:
        return axis_army_controls_strait

    return not axis_army_controls_strait


def are_adjacent(
    *,
    map_definition: MapDefinition,
    board: BoardState,
    country_definitions: Mapping[CountryId, CountryDefinition],
    acting_country_id: CountryId,
    first_space_id: SpaceId,
    second_space_id: SpaceId,
    purpose: AdjacencyPurpose,
    straits: Iterable[StraitDefinition] = (),
    modifiers: Iterable[AdjacencyModifier] = (),
) -> bool:
    """Return whether two spaces are adjacent for one rule query."""

    for space_id in (first_space_id, second_space_id):
        if space_id not in map_definition.spaces:
            raise ValueError(f"unknown space {space_id}")

    if first_space_id == second_space_id:
        return False

    acting_team = _team_for_country(
        acting_country_id,
        country_definitions,
    )

    space_pair = SpacePair(
        first_space_id,
        second_space_id,
    )

    applicable_modifiers = tuple(
        modifier
        for modifier in modifiers
        if modifier.spaces == space_pair
        and modifier.applies_to(
            country_id=acting_country_id,
            team=acting_team,
            purpose=purpose,
        )
    )

    # A restriction masks ordinary, strait, and card-created connections.
    if any(
        modifier.kind is AdjacencyModifierKind.REMOVE
        for modifier in applicable_modifiers
    ):
        return False

    if map_definition.are_ordinarily_adjacent(
        first_space_id,
        second_space_id,
    ):
        return True

    if any(
        strait.sea_spaces == space_pair
        and is_strait_open_for_team(
            strait=strait,
            board=board,
            country_definitions=country_definitions,
            team=acting_team,
        )
        for strait in straits
    ):
        return True

    return any(
        modifier.kind is AdjacencyModifierKind.ADD
        for modifier in applicable_modifiers
    )