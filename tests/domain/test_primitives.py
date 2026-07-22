import json

from qmg.domain import (
    CardId,
    CardType,
    CountryId,
    PieceType,
    RulesetId,
    SpaceId,
    SpaceType,
    Team,
    TurnStep,
)


def test_typed_ids_keep_string_runtime_representation() -> None:
    country_id = CountryId("germany")
    space_id = SpaceId("western_europe")
    card_id = CardId("ger_001")
    ruleset_id = RulesetId("base_game")

    assert country_id == "germany"
    assert space_id == "western_europe"
    assert card_id == "ger_001"
    assert ruleset_id == "base_game"


# 第一个测试输出的仍然是字符串


def test_enums_have_stable_string_values() -> None:
    assert Team.AXIS.value == "axis"
    assert SpaceType.LAND.value == "land"
    assert PieceType.ARMY.value == "army"
    assert CardType.BUILD_ARMY.value == "build_army"
    assert TurnStep.PLAY.value == "play"


# 第二个测试枚举值稳定


def test_string_enums_can_be_serialized_to_json() -> None:
    payload = {
        "team": Team.ALLIES,
        "piece_type": PieceType.NAVY,
        "card_type": CardType.SEA_BATTLE,
    }

    encoded = json.dumps(payload)
    decoded = json.loads(encoded)

    assert decoded == {
        "team": "allies",
        "piece_type": "navy",
        "card_type": "sea_battle",
    }


# 第三个测试字符串枚举可以直接序列化成 JSON（用于检查是否将枚举的表达正确地转成了str)


def test_total_war_vocabulary_is_available_but_not_enabled_by_default() -> None:
    assert PieceType.AIR_FORCE.value == "air_force"
    assert CardType.AIR_POWER.value == "air_power"
    assert CardType.BOLSTER.value == "bolster"
    assert TurnStep.AIR.value == "air"


# 第四个测试检查扩展词汇存在
