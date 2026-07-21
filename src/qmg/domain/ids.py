"""Strongly typed identifiers used by the domain model."""

from typing import NewType


CountryId = NewType("CountryId", str)
SpaceId = NewType("SpaceId", str)
CardId = NewType("CardId", str)
RulesetId = NewType("RulesetId", str)
StraitId = NewType("StraitId", str)
