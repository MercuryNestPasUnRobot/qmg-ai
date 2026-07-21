from qmg.domain import (
    BASE_COUNTRIES,
    GERMANY,
    ITALY,
    UNITED_KINGDOM,
    AdjacencyModifier,
    AdjacencyModifierKind,
    AdjacencyPurpose,
    BoardState,
    CardId,
    MapDefinition,
    PiecePlacement,
    PieceType,
    SpaceDefinition,
    SpaceId,
    SpacePair,
    SpaceType,
    StraitDefinition,
    StraitId,
    Team,
)
from qmg.rules import are_adjacent


LAND_A = SpaceId("land_a")
LAND_B = SpaceId("land_b")
STRAIT_CONTROL = SpaceId("strait_control")
SEA_A = SpaceId("sea_a")
SEA_B = SpaceId("sea_b")


def make_map_definition() -> MapDefinition:
    spaces = {
        LAND_A: SpaceDefinition(
            id=LAND_A,
            name="Land A",
            space_type=SpaceType.LAND,
        ),
        LAND_B: SpaceDefinition(
            id=LAND_B,
            name="Land B",
            space_type=SpaceType.LAND,
        ),
        STRAIT_CONTROL: SpaceDefinition(
            id=STRAIT_CONTROL,
            name="Strait Control",
            space_type=SpaceType.LAND,
        ),
        SEA_A: SpaceDefinition(
            id=SEA_A,
            name="Sea A",
            space_type=SpaceType.SEA,
        ),
        SEA_B: SpaceDefinition(
            id=SEA_B,
            name="Sea B",
            space_type=SpaceType.SEA,
        ),
    }

    return MapDefinition(
        spaces=spaces,
        ordinary_adjacency={
            LAND_A: frozenset({LAND_B}),
            LAND_B: frozenset({LAND_A}),
            STRAIT_CONTROL: frozenset(),
            SEA_A: frozenset(),
            SEA_B: frozenset(),
        },
    )


EXAMPLE_STRAIT = StraitDefinition(
    id=StraitId("example_strait"),
    sea_spaces=SpacePair(SEA_A, SEA_B),
    controlling_land_space_id=STRAIT_CONTROL,
)


def test_ordinary_adjacency_is_available_to_both_teams() -> None:
    map_definition = make_map_definition()

    assert are_adjacent(
        map_definition=map_definition,
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=GERMANY,
        first_space_id=LAND_A,
        second_space_id=LAND_B,
        purpose=AdjacencyPurpose.BUILD,
    )

    assert are_adjacent(
        map_definition=map_definition,
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=UNITED_KINGDOM,
        first_space_id=LAND_B,
        second_space_id=LAND_A,
        purpose=AdjacencyPurpose.SUPPLY,
    )


def test_uncontrolled_strait_is_open_only_to_allies() -> None:
    map_definition = make_map_definition()

    assert are_adjacent(
        map_definition=map_definition,
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=UNITED_KINGDOM,
        first_space_id=SEA_A,
        second_space_id=SEA_B,
        purpose=AdjacencyPurpose.BATTLE,
        straits=(EXAMPLE_STRAIT,),
    )

    assert not are_adjacent(
        map_definition=map_definition,
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=GERMANY,
        first_space_id=SEA_A,
        second_space_id=SEA_B,
        purpose=AdjacencyPurpose.BATTLE,
        straits=(EXAMPLE_STRAIT,),
    )


def test_axis_teammates_share_strait_control() -> None:
    board = BoardState().with_piece(
        PiecePlacement(
            country_id=GERMANY,
            piece_type=PieceType.ARMY,
            space_id=STRAIT_CONTROL,
        )
    )

    assert are_adjacent(
        map_definition=make_map_definition(),
        board=board,
        country_definitions=BASE_COUNTRIES,
        acting_country_id=ITALY,
        first_space_id=SEA_A,
        second_space_id=SEA_B,
        purpose=AdjacencyPurpose.BATTLE,
        straits=(EXAMPLE_STRAIT,),
    )

    assert not are_adjacent(
        map_definition=make_map_definition(),
        board=board,
        country_definitions=BASE_COUNTRIES,
        acting_country_id=UNITED_KINGDOM,
        first_space_id=SEA_A,
        second_space_id=SEA_B,
        purpose=AdjacencyPurpose.BATTLE,
        straits=(EXAMPLE_STRAIT,),
    )


def test_add_modifier_respects_team_and_purpose() -> None:
    modifier = AdjacencyModifier(
        source_card_id=CardId("temporary_route"),
        spaces=SpacePair(LAND_A, SEA_A),
        kind=AdjacencyModifierKind.ADD,
        purposes=frozenset({AdjacencyPurpose.BATTLE}),
        allowed_teams=frozenset({Team.AXIS}),
    )

    assert are_adjacent(
        map_definition=make_map_definition(),
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=GERMANY,
        first_space_id=LAND_A,
        second_space_id=SEA_A,
        purpose=AdjacencyPurpose.BATTLE,
        modifiers=(modifier,),
    )

    assert not are_adjacent(
        map_definition=make_map_definition(),
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=GERMANY,
        first_space_id=LAND_A,
        second_space_id=SEA_A,
        purpose=AdjacencyPurpose.SUPPLY,
        modifiers=(modifier,),
    )

    assert not are_adjacent(
        map_definition=make_map_definition(),
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=UNITED_KINGDOM,
        first_space_id=LAND_A,
        second_space_id=SEA_A,
        purpose=AdjacencyPurpose.BATTLE,
        modifiers=(modifier,),
    )


def test_remove_modifier_masks_an_ordinary_connection() -> None:
    modifier = AdjacencyModifier(
        source_card_id=CardId("blocked_route"),
        spaces=SpacePair(LAND_A, LAND_B),
        kind=AdjacencyModifierKind.REMOVE,
        purposes=frozenset({AdjacencyPurpose.SUPPLY}),
        allowed_teams=frozenset({Team.ALLIES}),
    )

    assert not are_adjacent(
        map_definition=make_map_definition(),
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=UNITED_KINGDOM,
        first_space_id=LAND_A,
        second_space_id=LAND_B,
        purpose=AdjacencyPurpose.SUPPLY,
        modifiers=(modifier,),
    )

    assert are_adjacent(
        map_definition=make_map_definition(),
        board=BoardState(),
        country_definitions=BASE_COUNTRIES,
        acting_country_id=GERMANY,
        first_space_id=LAND_A,
        second_space_id=LAND_B,
        purpose=AdjacencyPurpose.SUPPLY,
        modifiers=(modifier,),
    )