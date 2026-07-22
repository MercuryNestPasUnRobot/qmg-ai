"""Tests for the authoritative immutable game state."""

import pytest

from qmg.domain import (
    GERMANY,
    UNITED_KINGDOM,
    BoardState,
    CardId,
    CountryCardState,
    GameState,
    RulesetId,
    SpaceId,
    Team,
    TurnStep,
)


GERMANY_HOME = SpaceId("germany")
UNITED_KINGDOM_HOME = SpaceId("united_kingdom")


def make_germany_card_state() -> CountryCardState:
    return CountryCardState(
        country_id=GERMANY,
        draw_deck=(
            CardId("draw_top"),
            CardId("draw_second"),
        ),
        hand=(
            CardId("hand_one"),
            CardId("hand_two"),
        ),
        discard_pile=(CardId("discard_top"),),
        face_down_responses=(CardId("hidden_response"),),
        face_up_statuses=(CardId("visible_status"),),
    )


def make_game_state() -> GameState:
    return GameState(
        ruleset_id=RulesetId("base_game"),
        round_number=1,
        active_country_id=GERMANY,
        current_step=TurnStep.PLAY,
        board=BoardState(),
        country_card_states={
            GERMANY: make_germany_card_state(),
        },
        victory_points={
            Team.AXIS: 0,
            Team.ALLIES: 0,
        },
        current_home_spaces={
            GERMANY: GERMANY_HOME,
        },
    )


def test_country_card_state_exposes_card_zones() -> None:
    cards = make_germany_card_state()

    assert cards.hand_size == 2
    assert cards.face_down_response_count == 1
    assert cards.top_draw_card == CardId("draw_top")
    assert cards.top_discard_card == CardId("discard_top")


def test_empty_card_piles_have_no_top_card() -> None:
    cards = CountryCardState(
        country_id=GERMANY,
    )

    assert cards.top_draw_card is None
    assert cards.top_discard_card is None


def test_game_state_exposes_authoritative_values() -> None:
    state = make_game_state()

    assert state.round_number == 1
    assert state.active_country_id == GERMANY
    assert state.current_step is TurnStep.PLAY
    assert state.cards_for(GERMANY).hand_size == 2
    assert state.score_for(Team.AXIS) == 0
    assert state.home_space_for(GERMANY) == GERMANY_HOME


def test_game_state_copies_input_mappings() -> None:
    card_states = {
        GERMANY: make_germany_card_state(),
    }
    scores = {
        Team.AXIS: 0,
        Team.ALLIES: 0,
    }
    home_spaces = {
        GERMANY: GERMANY_HOME,
    }

    state = GameState(
        ruleset_id=RulesetId("base_game"),
        round_number=1,
        active_country_id=GERMANY,
        current_step=TurnStep.PLAY,
        board=BoardState(),
        country_card_states=card_states,
        victory_points=scores,
        current_home_spaces=home_spaces,
    )

    card_states.clear()
    scores[Team.AXIS] = 99
    home_spaces[GERMANY] = SpaceId("changed")

    assert state.cards_for(GERMANY).hand_size == 2
    assert state.score_for(Team.AXIS) == 0
    assert state.home_space_for(GERMANY) == GERMANY_HOME


def test_card_state_mapping_key_must_match_country() -> None:
    with pytest.raises(
        ValueError,
        match="does not match",
    ):
        GameState(
            ruleset_id=RulesetId("base_game"),
            round_number=1,
            active_country_id=GERMANY,
            current_step=TurnStep.PLAY,
            board=BoardState(),
            country_card_states={
                GERMANY: CountryCardState(
                    country_id=UNITED_KINGDOM,
                ),
            },
            victory_points={
                Team.AXIS: 0,
                Team.ALLIES: 0,
            },
            current_home_spaces={
                GERMANY: GERMANY_HOME,
            },
        )


def test_game_state_requires_both_team_scores() -> None:
    with pytest.raises(
        ValueError,
        match="both Axis and Allies",
    ):
        GameState(
            ruleset_id=RulesetId("base_game"),
            round_number=1,
            active_country_id=GERMANY,
            current_step=TurnStep.PLAY,
            board=BoardState(),
            country_card_states={
                GERMANY: make_germany_card_state(),
            },
            victory_points={
                Team.AXIS: 0,
            },
            current_home_spaces={
                GERMANY: GERMANY_HOME,
            },
        )


def test_round_number_must_be_positive() -> None:
    with pytest.raises(
        ValueError,
        match="at least 1",
    ):
        GameState(
            ruleset_id=RulesetId("base_game"),
            round_number=0,
            active_country_id=GERMANY,
            current_step=TurnStep.PLAY,
            board=BoardState(),
            country_card_states={
                GERMANY: make_germany_card_state(),
            },
            victory_points={
                Team.AXIS: 0,
                Team.ALLIES: 0,
            },
            current_home_spaces={
                GERMANY: GERMANY_HOME,
            },
        )
