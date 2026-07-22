import pytest

from qmg.domain import (
    AdjacencyModifier,
    AdjacencyModifierKind,
    AdjacencyPurpose,
    CardId,
    CountryId,
    SpaceId,
    SpacePair,
    StraitDefinition,
    StraitId,
    Team,
)


SPACE_A = SpaceId("space_a")
SPACE_B = SpaceId("space_b")
SPACE_C = SpaceId("space_c")


def test_space_pair_is_order_independent() -> None:
    first = SpacePair(SPACE_A, SPACE_B)
    second = SpacePair(SPACE_B, SPACE_A)

    assert first == second


def test_space_pair_returns_opposite_endpoint() -> None:
    pair = SpacePair(SPACE_A, SPACE_B)

    assert pair.contains(SPACE_A)
    assert pair.other(SPACE_A) == SPACE_B
    assert pair.other(SPACE_B) == SPACE_A


def test_space_pair_rejects_self_connection() -> None:
    with pytest.raises(
        ValueError,
        match="two distinct spaces",
    ):
        SpacePair(SPACE_A, SPACE_A)


def test_space_pair_rejects_unknown_endpoint_request() -> None:
    pair = SpacePair(SPACE_A, SPACE_B)

    with pytest.raises(
        ValueError,
        match="is not part of this connection",
    ):
        pair.other(SPACE_C)


def test_strait_definition_records_static_map_information() -> None:
    strait = StraitDefinition(
        id=StraitId("example_strait"),
        sea_spaces=SpacePair(SPACE_A, SPACE_B),
        controlling_land_space_id=SPACE_C,
    )

    assert strait.id == StraitId("example_strait")
    assert strait.sea_spaces.contains(SPACE_A)
    assert strait.controlling_land_space_id == SPACE_C


def test_adjacency_modifier_applies_to_matching_scope() -> None:
    germany = CountryId("germany")

    modifier = AdjacencyModifier(
        source_card_id=CardId("example_card"),
        spaces=SpacePair(SPACE_A, SPACE_B),
        kind=AdjacencyModifierKind.ADD,
        purposes=frozenset(
            {
                AdjacencyPurpose.BATTLE,
            }
        ),
        allowed_teams=frozenset(
            {
                Team.AXIS,
            }
        ),
    )

    assert modifier.applies_to(
        country_id=germany,
        team=Team.AXIS,
        purpose=AdjacencyPurpose.BATTLE,
    )

    assert not modifier.applies_to(
        country_id=germany,
        team=Team.ALLIES,
        purpose=AdjacencyPurpose.BATTLE,
    )

    assert not modifier.applies_to(
        country_id=germany,
        team=Team.AXIS,
        purpose=AdjacencyPurpose.SUPPLY,
    )


def test_country_scope_can_narrow_team_scope() -> None:
    germany = CountryId("germany")
    italy = CountryId("italy")

    modifier = AdjacencyModifier(
        source_card_id=CardId("german_only_card"),
        spaces=SpacePair(SPACE_A, SPACE_B),
        kind=AdjacencyModifierKind.ADD,
        purposes=frozenset(
            {
                AdjacencyPurpose.BUILD,
            }
        ),
        allowed_teams=frozenset(
            {
                Team.AXIS,
            }
        ),
        allowed_countries=frozenset(
            {
                germany,
            }
        ),
    )

    assert modifier.applies_to(
        country_id=germany,
        team=Team.AXIS,
        purpose=AdjacencyPurpose.BUILD,
    )

    assert not modifier.applies_to(
        country_id=italy,
        team=Team.AXIS,
        purpose=AdjacencyPurpose.BUILD,
    )


def test_adjacency_modifier_requires_a_purpose() -> None:
    with pytest.raises(
        ValueError,
        match="at least one purpose",
    ):
        AdjacencyModifier(
            source_card_id=CardId("example_card"),
            spaces=SpacePair(SPACE_A, SPACE_B),
            kind=AdjacencyModifierKind.ADD,
            purposes=frozenset(),
        )
