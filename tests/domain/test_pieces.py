import pytest

from qmg.domain import (
    BoardState,
    CountryId,
    PiecePlacement,
    PieceType,
    SpaceId,
)


GERMANY = CountryId("germany")
ITALY = CountryId("italy")

GERMANY_SPACE = SpaceId("germany")
WESTERN_EUROPE = SpaceId("western_europe")


GERMAN_ARMY = PiecePlacement(
    country_id=GERMANY,
    piece_type=PieceType.ARMY,
    space_id=GERMANY_SPACE,
)

ITALIAN_ARMY = PiecePlacement(
    country_id=ITALY,
    piece_type=PieceType.ARMY,
    space_id=GERMANY_SPACE,
)


def test_piece_placement_records_piece_identity() -> None:
    assert GERMAN_ARMY.country_id == GERMANY
    assert GERMAN_ARMY.piece_type is PieceType.ARMY
    assert GERMAN_ARMY.space_id == GERMANY_SPACE


def test_board_state_queries_pieces_by_space() -> None:
    board = BoardState(
        placements=frozenset(
            {
                GERMAN_ARMY,
                ITALIAN_ARMY,
            }
        )
    )

    assert board.pieces_at(GERMANY_SPACE) == frozenset(
        {
            GERMAN_ARMY,
            ITALIAN_ARMY,
        }
    )
    assert board.countries_at(GERMANY_SPACE) == frozenset(
        {
            GERMANY,
            ITALY,
        }
    )


def test_board_state_queries_pieces_by_country() -> None:
    second_german_army = PiecePlacement(
        country_id=GERMANY,
        piece_type=PieceType.ARMY,
        space_id=WESTERN_EUROPE,
    )

    board = BoardState(
        placements=frozenset(
            {
                GERMAN_ARMY,
                second_german_army,
                ITALIAN_ARMY,
            }
        )
    )

    assert board.pieces_for_country(GERMANY) == frozenset(
        {
            GERMAN_ARMY,
            second_german_army,
        }
    )
    assert board.count_pieces(GERMANY) == 2
    assert board.count_pieces(GERMANY, PieceType.ARMY) == 2
    assert board.count_pieces(GERMANY, PieceType.NAVY) == 0


def test_adding_a_piece_returns_a_new_board() -> None:
    original = BoardState()

    updated = original.with_piece(GERMAN_ARMY)

    assert original.placements == frozenset()
    assert updated.has_piece(
        country_id=GERMANY,
        piece_type=PieceType.ARMY,
        space_id=GERMANY_SPACE,
    )


def test_duplicate_piece_placement_is_rejected() -> None:
    board = BoardState(
        placements=frozenset(
            {
                GERMAN_ARMY,
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="already exists",
    ):
        board.with_piece(GERMAN_ARMY)


def test_removing_a_piece_returns_a_new_board() -> None:
    original = BoardState(
        placements=frozenset(
            {
                GERMAN_ARMY,
            }
        )
    )

    updated = original.without_piece(GERMAN_ARMY)

    assert GERMAN_ARMY in original.placements
    assert GERMAN_ARMY not in updated.placements


def test_removing_an_unknown_piece_is_rejected() -> None:
    board = BoardState()

    with pytest.raises(
        ValueError,
        match="does not exist",
    ):
        board.without_piece(GERMAN_ARMY)


def test_board_can_represent_ruleset_specific_colocation() -> None:
    air_force = PiecePlacement(
        country_id=GERMANY,
        piece_type=PieceType.AIR_FORCE,
        space_id=GERMANY_SPACE,
    )

    board = BoardState(
        placements=frozenset(
            {
                GERMAN_ARMY,
                air_force,
            }
        )
    )

    assert board.pieces_at(GERMANY_SPACE) == frozenset(
        {
            GERMAN_ARMY,
            air_force,
        }
    )
