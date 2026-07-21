"""Board piece placement and immutable board state."""

from dataclasses import dataclass

from qmg.domain.enums import PieceType
from qmg.domain.ids import CountryId, SpaceId


@dataclass(frozen=True, slots=True)
class PiecePlacement:
    """One country's piece occupying one board space."""

    country_id: CountryId
    piece_type: PieceType
    space_id: SpaceId

    def __post_init__(self) -> None:
        """Validate piece identity and location."""

        if not self.country_id:
            raise ValueError("piece country id must not be empty")

        if not self.space_id:
            raise ValueError("piece space id must not be empty")


@dataclass(frozen=True, slots=True)
class BoardState:
    """Immutable collection of pieces currently on the board.

    This object stores placements but does not decide whether a placement is
    legal under a particular ruleset.
    """

    placements: frozenset[PiecePlacement] = frozenset()

    def __post_init__(self) -> None:
        """Copy the placement collection into an immutable representation."""

        object.__setattr__(
            self,
            "placements",
            frozenset(self.placements),
        )

    def pieces_at(
        self,
        space_id: SpaceId,
    ) -> frozenset[PiecePlacement]:
        """Return all pieces occupying one space."""

        return frozenset(
            placement
            for placement in self.placements
            if placement.space_id == space_id
        )

    def pieces_for_country(
        self,
        country_id: CountryId,
    ) -> frozenset[PiecePlacement]:
        """Return all pieces belonging to one country."""

        return frozenset(
            placement
            for placement in self.placements
            if placement.country_id == country_id
        )

    def countries_at(
        self,
        space_id: SpaceId,
    ) -> frozenset[CountryId]:
        """Return the countries with at least one piece in a space."""

        return frozenset(
            placement.country_id
            for placement in self.pieces_at(space_id)
        )

    def has_piece(
        self,
        *,
        country_id: CountryId,
        piece_type: PieceType,
        space_id: SpaceId,
    ) -> bool:
        """Return whether an exact piece placement exists."""

        return (
            PiecePlacement(
                country_id=country_id,
                piece_type=piece_type,
                space_id=space_id,
            )
            in self.placements
        )

    def count_pieces(
        self,
        country_id: CountryId,
        piece_type: PieceType | None = None,
    ) -> int:
        """Count one country's pieces, optionally filtering by type."""

        return sum(
            1
            for placement in self.placements
            if placement.country_id == country_id
            and (
                piece_type is None
                or placement.piece_type is piece_type
            )
        )

    def with_piece(
        self,
        placement: PiecePlacement,
    ) -> "BoardState":
        """Return a new board containing an additional placement."""

        if placement in self.placements:
            raise ValueError("piece placement already exists")

        return BoardState(
            placements=self.placements | frozenset({placement}),
        )

    def without_piece(
        self,
        placement: PiecePlacement,
    ) -> "BoardState":
        """Return a new board without an existing placement."""

        if placement not in self.placements:
            raise ValueError("piece placement does not exist")

        return BoardState(
            placements=self.placements - frozenset({placement}),
        )