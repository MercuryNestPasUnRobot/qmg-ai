"""Tests for static card definitions."""

from dataclasses import FrozenInstanceError

import pytest

from qmg.domain import (
    GERMANY,
    CardDefinition,
    CardId,
    CardType,
)


def test_card_definition_stores_basic_properties() -> None:
    card = CardDefinition(
        id=CardId("germany_build_army"),
        name="Build Army",
        country_id=GERMANY,
        card_type=CardType.BUILD_ARMY,
    )

    assert card.id == CardId("germany_build_army")
    assert card.name == "Build Army"
    assert card.country_id == GERMANY
    assert card.card_type is CardType.BUILD_ARMY
    assert card.rules_text == ""
    assert card.effect_key is None


def test_card_definition_normalizes_text_fields() -> None:
    card = CardDefinition(
        id=CardId("germany_blitzkrieg"),
        name="  Blitzkrieg  ",
        country_id=GERMANY,
        card_type=CardType.STATUS,
        rules_text=(
            "  Use once per turn when you battle a land space.  "
        ),
        effect_key="  status.blitzkrieg  ",
    )

    assert card.name == "Blitzkrieg"
    assert card.rules_text == (
        "Use once per turn when you battle a land space."
    )
    assert card.effect_key == "status.blitzkrieg"


def test_card_definition_rejects_empty_name() -> None:
    with pytest.raises(
        ValueError,
        match="card name must not be empty",
    ):
        CardDefinition(
            id=CardId("invalid_card"),
            name="   ",
            country_id=GERMANY,
            card_type=CardType.EVENT,
        )


def test_card_definition_rejects_blank_effect_key() -> None:
    with pytest.raises(
        ValueError,
        match="card effect key must not be empty",
    ):
        CardDefinition(
            id=CardId("invalid_effect"),
            name="Invalid Effect",
            country_id=GERMANY,
            card_type=CardType.STATUS,
            effect_key="   ",
        )


def test_card_definition_is_immutable() -> None:
    card = CardDefinition(
        id=CardId("germany_build_army"),
        name="Build Army",
        country_id=GERMANY,
        card_type=CardType.BUILD_ARMY,
    )

    with pytest.raises(FrozenInstanceError):
        setattr(card, "name", "Changed")
        