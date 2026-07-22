"""Authoritative immutable match state."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from qmg.domain.connections import AdjacencyModifier
from qmg.domain.enums import Team, TurnStep
from qmg.domain.ids import CardId, CountryId, RulesetId, SpaceId
from qmg.domain.pieces import BoardState


@dataclass(frozen=True, slots=True)
class CountryCardState:
    """Immutable card zones belonging to one country.

    The first item in the draw deck and discard pile is considered the top.
    Card IDs may appear more than once because several physical cards may
    share the same card definition.
    """

    country_id: CountryId
    draw_deck: tuple[CardId, ...] = ()
    hand: tuple[CardId, ...] = ()
    discard_pile: tuple[CardId, ...] = ()
    face_down_responses: tuple[CardId, ...] = ()
    face_up_statuses: tuple[CardId, ...] = ()

    def __post_init__(self) -> None:
        """Validate the owner and freeze all card collections."""

        if not self.country_id:
            raise ValueError("card-state country id must not be empty")

        object.__setattr__(self, "draw_deck", tuple(self.draw_deck))
        object.__setattr__(self, "hand", tuple(self.hand))
        object.__setattr__(
            self,
            "discard_pile",
            tuple(self.discard_pile),
        )
        object.__setattr__(
            self,
            "face_down_responses",
            tuple(self.face_down_responses),
        )
        object.__setattr__(
            self,
            "face_up_statuses",
            tuple(self.face_up_statuses),
        )

    @property
    def hand_size(self) -> int:
        """Return the number of cards currently in hand."""

        return len(self.hand)

    @property
    def face_down_response_count(self) -> int:
        """Return the number of hidden Response cards on the table."""

        return len(self.face_down_responses)

    @property
    def top_draw_card(self) -> CardId | None:
        """Return the top draw-deck card, if one exists."""

        if not self.draw_deck:
            return None

        return self.draw_deck[0]

    @property
    def top_discard_card(self) -> CardId | None:
        """Return the publicly visible top discard card."""

        if not self.discard_pile:
            return None

        return self.discard_pile[0]


@dataclass(frozen=True, slots=True)
class GameState:
    """Complete authoritative snapshot of one match.

    Static definitions such as the map, countries, cards, and straits are
    stored in the ruleset rather than copied into every game state.
    """

    ruleset_id: RulesetId
    round_number: int
    active_country_id: CountryId
    current_step: TurnStep
    board: BoardState
    country_card_states: Mapping[CountryId, CountryCardState]
    victory_points: Mapping[Team, int]
    current_home_spaces: Mapping[CountryId, SpaceId]
    adjacency_modifiers: tuple[AdjacencyModifier, ...] = ()

    def __post_init__(self) -> None:
        """Validate and freeze nested state collections."""

        if not self.ruleset_id:
            raise ValueError("ruleset id must not be empty")

        if self.round_number < 1:
            raise ValueError("round number must be at least 1")

        if not self.active_country_id:
            raise ValueError("active country id must not be empty")

        card_states = dict(self.country_card_states)

        for country_id, card_state in card_states.items():
            if card_state.country_id != country_id:
                raise ValueError(
                    f"card-state key {country_id} does not match "
                    f"state country {card_state.country_id}"
                )

        if self.active_country_id not in card_states:
            raise ValueError("active country must have a country card state")

        victory_points = dict(self.victory_points)

        if set(victory_points) != set(Team):
            raise ValueError("victory points must contain both Axis and Allies")

        home_spaces = dict(self.current_home_spaces)

        for country_id, space_id in home_spaces.items():
            if not country_id:
                raise ValueError("home-space country id must not be empty")

            if not space_id:
                raise ValueError(f"home space for {country_id} must not be empty")

        if self.active_country_id not in home_spaces:
            raise ValueError("active country must have a current home space")

        object.__setattr__(
            self,
            "country_card_states",
            MappingProxyType(card_states),
        )
        object.__setattr__(
            self,
            "victory_points",
            MappingProxyType(victory_points),
        )
        object.__setattr__(
            self,
            "current_home_spaces",
            MappingProxyType(home_spaces),
        )
        object.__setattr__(
            self,
            "adjacency_modifiers",
            tuple(self.adjacency_modifiers),
        )

    def cards_for(
        self,
        country_id: CountryId,
    ) -> CountryCardState:
        """Return one country's complete authoritative card state."""

        return self.country_card_states[country_id]

    def score_for(self, team: Team) -> int:
        """Return one team's current Victory Point total."""

        return self.victory_points[team]

    def home_space_for(
        self,
        country_id: CountryId,
    ) -> SpaceId:
        """Return one country's current, possibly modified, Home space."""

        return self.current_home_spaces[country_id]
