import pytest

from qmg.domain import MapDefinition, SpaceDefinition, SpaceId, SpaceType


LAND_A = SpaceId("land_a")
LAND_B = SpaceId("land_b")
SEA_A = SpaceId("sea_a")


def make_sample_spaces() -> dict[SpaceId, SpaceDefinition]:
    return {
        LAND_A: SpaceDefinition(
            id=LAND_A,
            name="Land A",
            space_type=SpaceType.LAND,
            is_printed_supply_space=True,
        ),
        LAND_B: SpaceDefinition(
            id=LAND_B,
            name="Land B",
            space_type=SpaceType.LAND,
        ),
        SEA_A: SpaceDefinition(
            id=SEA_A,
            name="Sea A",
            space_type=SpaceType.SEA,
        ),
    }


def make_sample_map() -> MapDefinition:
    return MapDefinition(
        spaces=make_sample_spaces(),
        ordinary_adjacency={
            LAND_A: frozenset({LAND_B, SEA_A}),
            LAND_B: frozenset({LAND_A}),
            SEA_A: frozenset({LAND_A}),
        },
    )


def test_space_definition_stores_printed_properties() -> None:
    space = SpaceDefinition(
        id=LAND_A,
        name="  Land A  ",
        space_type=SpaceType.LAND,
        is_printed_supply_space=True,
    )

    assert space.name == "Land A"
    assert space.space_type is SpaceType.LAND
    assert space.is_printed_supply_space


def test_map_definition_exposes_ordinary_adjacency() -> None:
    map_definition = make_sample_map()

    assert map_definition.are_ordinarily_adjacent(LAND_A, LAND_B)
    assert map_definition.are_ordinarily_adjacent(LAND_B, LAND_A)
    assert not map_definition.are_ordinarily_adjacent(LAND_B, SEA_A)

    assert map_definition.neighbors(LAND_A) == frozenset(
        {
            LAND_B,
            SEA_A,
        }
    )


def test_map_definition_copies_input_mappings() -> None:
    spaces = make_sample_spaces()
    adjacency = {
        LAND_A: frozenset({LAND_B}),
        LAND_B: frozenset({LAND_A}),
        SEA_A: frozenset(),
    }

    map_definition = MapDefinition(
        spaces=spaces,
        ordinary_adjacency=adjacency,
    )

    spaces.clear()
    adjacency.clear()

    assert map_definition.space(LAND_A).name == "Land A"
    assert map_definition.are_ordinarily_adjacent(LAND_A, LAND_B)


def test_missing_adjacency_entry_becomes_empty_neighbor_set() -> None:
    map_definition = MapDefinition(
        spaces=make_sample_spaces(),
        ordinary_adjacency={
            LAND_A: frozenset({LAND_B}),
            LAND_B: frozenset({LAND_A}),
        },
    )

    assert map_definition.neighbors(SEA_A) == frozenset()


def test_unknown_adjacent_space_is_rejected() -> None:
    unknown_space = SpaceId("unknown")

    with pytest.raises(ValueError, match="unknown space"):
        MapDefinition(
            spaces=make_sample_spaces(),
            ordinary_adjacency={
                LAND_A: frozenset({unknown_space}),
            },
        )


def test_asymmetric_adjacency_is_rejected() -> None:
    with pytest.raises(ValueError, match="must be symmetric"):
        MapDefinition(
            spaces=make_sample_spaces(),
            ordinary_adjacency={
                LAND_A: frozenset({LAND_B}),
                LAND_B: frozenset(),
            },
        )


def test_self_adjacency_is_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be adjacent to itself"):
        MapDefinition(
            spaces=make_sample_spaces(),
            ordinary_adjacency={
                LAND_A: frozenset({LAND_A}),
            },
        )
