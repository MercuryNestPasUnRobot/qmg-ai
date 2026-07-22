import pytest

from qmg.domain import (
    BASE_COUNTRIES,
    FRANCE,
    GERMANY,
    UNITED_KINGDOM,
    CountryDefinition,
    PieceType,
    SpaceId,
    Team,
)


def test_base_country_definition_matches_rulebook() -> None:
    germany = BASE_COUNTRIES[GERMANY]

    assert germany.team is Team.AXIS
    assert germany.initial_home_space_id == SpaceId("germany")
    assert germany.piece_limit(PieceType.ARMY) == 7
    assert germany.piece_limit(PieceType.NAVY) == 3
    assert germany.piece_limit(PieceType.AIR_FORCE) == 0


def test_base_country_has_its_own_turn_and_deck() -> None:
    germany = BASE_COUNTRIES[GERMANY]

    assert germany.has_own_turn
    assert germany.has_own_deck
    assert germany.turn_country_id == GERMANY
    assert germany.deck_country_id == GERMANY


def test_auxiliary_country_can_use_another_countrys_turn() -> None:
    france = CountryDefinition(
        id=FRANCE,
        team=Team.ALLIES,
        initial_home_space_id=SpaceId("western_europe"),
        turn_country_id=UNITED_KINGDOM,
        deck_country_id=None,
        piece_limits={
            PieceType.ARMY: 3,
            PieceType.NAVY: 2,
            PieceType.AIR_FORCE: 1,
        },
    )

    assert not france.has_own_turn
    assert not france.has_own_deck
    assert france.turn_country_id == UNITED_KINGDOM


def test_country_definition_copies_piece_limits() -> None:
    limits = {
        PieceType.ARMY: 3,
    }

    definition = CountryDefinition(
        id=FRANCE,
        team=Team.ALLIES,
        initial_home_space_id=SpaceId("western_europe"),
        turn_country_id=UNITED_KINGDOM,
        deck_country_id=None,
        piece_limits=limits,
    )

    limits[PieceType.ARMY] = 99

    assert definition.piece_limit(PieceType.ARMY) == 3


def test_negative_piece_limit_is_rejected() -> None:
    with pytest.raises(ValueError, match="must be non-negative"):
        CountryDefinition(
            id=FRANCE,
            team=Team.ALLIES,
            initial_home_space_id=SpaceId("western_europe"),
            turn_country_id=UNITED_KINGDOM,
            deck_country_id=None,
            piece_limits={
                PieceType.ARMY: -1,
            },
        )
