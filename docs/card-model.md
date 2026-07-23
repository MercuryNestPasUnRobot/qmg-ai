# Card Model Audit and Minimal Refactor

Status: Proposed

Scope: Card identity, card zones, ability dispatch, and the minimum runtime seam required before implementing card effects

Out of scope: Implementing card rules, changing gameplay code, or designing a complete card DSL

## Decision summary

Keep the current immutable domain model, explicit per-country card zones, `CardType`,
and the hybrid “reusable primitives plus specialised handlers” direction.

Before implementing card effects, make two small structural changes:

1. Separate a reusable card definition from a physical card instance.
2. Replace the single card-level `effect_key` with one or more ability definitions
   that dispatch through registered handlers.

Then add a small resolution-frame protocol when the first card is implemented.
Do not build a general trigger/cost/effect DSL yet.

No Git history rollback is required. The current model can be migrated forward in
small, testable commits.

## Sources reviewed

Repository:

- `src/qmg/domain/cards.py`
- `src/qmg/domain/state.py`
- `src/qmg/domain/connections.py`
- `src/qmg/domain/enums.py`
- `src/qmg/rules/adjacency.py`
- related domain and rule tests
- `docs/architecture.md`
- `PLAN.md`

Rules:

- Base rulebook, pages 10 and 13-16
- Total War rulebook, pages 3-9

The relevant rule constraints are:

- Each country has its own deck, hand, discard pile, face-down Responses, and
  face-up Status cards.
- A card can contain multiple actions. They resolve in printed order, one at a
  time, and failure of one benefit does not normally prevent later benefits.
- Reactions resolve immediately, alternate between teams, and can trigger nested
  reactions that finish before resolution returns to the original trigger.
- A trigger and its cost are completed before the reaction effect.
- Discards occur before other activities stated on a card.
- A Status remains on the table and may be limited once per trigger or once per
  turn. A Response must already be face down on the table and is discarded after
  use.
- A Bolster may be used directly from hand and can be cancelled after declaration
  but before its text resolves.
- `Build` and `Recruit`, and `Battle` and `Eliminate`, are distinct rule concepts.

## What is already sound

The following choices should be preserved:

- `CardDefinition` is immutable and separate from mutable match state.
- `CountryCardState` preserves deck and discard order with tuples.
- The authoritative `GameState` contains hidden information; an observation layer
  can redact it later.
- Card zones are explicit rather than represented by an untyped bag.
- `CardType` includes the base game and Total War vocabulary.
- Card-specific behaviour is intended to live outside `qmg.domain`.
- Temporary adjacency changes already carry their source card and are resolved by
  the rules layer.

These are compatible with search-based AI and do not justify a rewrite.

## Audit findings

### 1. `CardId` has two incompatible meanings

`CardDefinition.id` uses `CardId` as the identity of a reusable definition.
`CountryCardState` also stores `CardId` values while explicitly allowing the same
value to occur more than once for multiple physical cards.

That is sufficient for counting cards, but not for tracking a particular
face-down Response, face-up Status, discarded card, or source of a continuing
effect. Two identical physical cards become indistinguishable.

This ambiguity also reaches `AdjacencyModifier.source_card_id`: a continuing
effect should refer to the particular card on the table, not merely its shared
definition.

### 2. A single card-level `effect_key` is too coarse

`CardDefinition.effect_key` assumes one dispatch point for the entire card.
However, one card may have:

- a play-from-hand action;
- a persistent Status rule;
- a triggered Status or Response ability;
- multiple ordered effect steps;
- an activation limit.

Putting all of that behind one opaque card-level handler would force the handler
to rediscover activation context and lifecycle state. It would also make legal
action generation and AI inspection unnecessarily opaque.

### 3. The state represents zones but not an in-progress card resolution

The current explicit zones are correct, but the model has no place for a declared
Event or Bolster whose text has not finished resolving. This matters because a
reaction can occur between ordered actions, and Total War contains cancellation
after declaration but before text resolution.

This is a runtime gap, not a reason to replace the zone model.

### 4. Usage and duration belong to runtime state

“Once per trigger,” “once per turn,” and “until the end of the turn” cannot live
only in a static definition or an ad-hoc handler closure. Search, replay, save/load,
and deterministic tests require them to be represented in immutable match state.

### 5. A full declarative card language would be premature

The rulebooks prove the need for ordered effects, nested reactions, and card
lifecycle tracking. They do not prove that every target predicate, cost, trigger,
and effect should immediately become a universal data language.

A large DSL now would delay the first playable card and is likely to encode the
wrong abstractions before the real card catalogue has been classified.

## Minimal target model

### Identifiers

Introduce distinct IDs:

```python
CardDefinitionId = NewType("CardDefinitionId", str)
CardInstanceId = NewType("CardInstanceId", str)
AbilityId = NewType("AbilityId", str)
```

During migration, `CardId` may remain as a deprecated alias for
`CardDefinitionId` for one commit if that makes the change easier to review.
New code should not use the ambiguous name.

### Static definitions

```python
@dataclass(frozen=True, slots=True)
class CardInstance:
    id: CardInstanceId
    definition_id: CardDefinitionId


@dataclass(frozen=True, slots=True)
class AbilityDefinition:
    id: AbilityId
    activation: ActivationMode
    handler_key: str
    usage_limit: UsageLimit = UsageLimit.UNLIMITED


@dataclass(frozen=True, slots=True)
class CardDefinition:
    id: CardDefinitionId
    name: str
    country_id: CountryId
    card_type: CardType
    rules_text: str = ""
    abilities: tuple[AbilityDefinition, ...] = ()
```

`country_id` may remain unchanged to minimise churn. Its documented meaning should
be “the country whose deck contains this card,” not necessarily the country whose
pieces an effect manipulates.

`ActivationMode` only needs the modes proven by current rules:

```text
PLAY_FROM_HAND
PLAY_AS_STATUS
PLAY_AS_RESPONSE
ACTIVATE_STATUS
REVEAL_RESPONSE
USE_BOLSTER_FROM_HAND
USE_AIR_POWER
```

`UsageLimit` initially needs:

```text
UNLIMITED
ONCE_PER_TRIGGER
ONCE_PER_TURN
```

Do not add trigger predicates, target selectors, costs, or effect syntax to the
domain model in this first refactor. The registered handler can supply those until
several representative cards demonstrate a stable shared structure.

### Card zones

Retain the explicit `CountryCardState` fields, but change their element type from
`CardId` to `CardInstanceId`:

```text
draw_deck
hand
discard_pile
face_down_responses
face_up_statuses
```

This preserves ordering and information-boundary semantics.

Do not replace these fields with `Mapping[CardZone, tuple[...]]`; the zones have
different visibility and ordering rules, so explicit fields are safer.

### In-progress resolution

When the first executable card is added, introduce a minimal immutable frame:

```python
@dataclass(frozen=True, slots=True)
class ResolutionFrame:
    source_card_instance_id: CardInstanceId
    ability_id: AbilityId
    next_step_index: int
    context: ResolutionContext
    disposition: CardDisposition
```

The handler expands an ability into ordered effect steps. The engine resolves one
step, emits events and reaction opportunities, then resumes the frame.

Only cards played from hand need to leave the hand while resolving. A Status being
activated remains in `face_up_statuses`; its frame merely references that
instance. A Response moves from `face_down_responses` into the in-progress
resolution and is discarded when complete.

Represent in-progress cards through the resolution stack rather than adding a
general-purpose `RESOLVING` field to every `CountryCardState`.

### Handler boundary

Keep specialised Python handlers, but make the contract narrow:

```text
ability definition + game state + activation context
    -> ordered effect specifications or a decision request
```

Handlers must not mutate `GameState` directly. Only the rules runtime applies
effects and creates the next immutable state.

Start with a small semantic effect vocabulary:

```text
BuildPiece
RecruitPiece
BattleSpace
EliminatePiece
DiscardCards
DrawCards
GainVictoryPoints
AddContinuousEffect
```

Preserve `Build` versus `Recruit` and `Battle` versus `Eliminate` as separate
effects because their legality and reaction behaviour differ.

### Runtime bookkeeping

Add only when the first matching card requires it:

- `used_abilities_this_turn: frozenset[(CardInstanceId, AbilityId)]`
- a trigger-scoped set for once-per-trigger Status use;
- `active_effects`, each with source instance, payload, and explicit expiration;
- a resolution stack and reaction-window state.

`AdjacencyModifier` should eventually reference `CardInstanceId`. It may later
become one payload of a general `ActiveEffect`, but that generalisation is not
required in the identity migration.

## Migration plan

Each step should be a separate, passing commit.

### Step 1 - Split identity

- Add `CardDefinitionId`, `CardInstanceId`, and `AbilityId`.
- Add immutable `CardInstance`.
- Change `CardDefinition.id` to `CardDefinitionId`.
- Change all `CountryCardState` zones to `CardInstanceId`.
- Change `AdjacencyModifier` source to `source_card_instance_id`.
- Update tests and public exports.

No card execution behaviour changes in this step.

### Step 2 - Replace card-level dispatch

- Add `AbilityDefinition`, `ActivationMode`, and `UsageLimit`.
- Replace `CardDefinition.effect_key` with
  `abilities: tuple[AbilityDefinition, ...]`.
- Add validation for unique ability IDs within a card and non-blank handler keys.
- Keep actual handlers unimplemented.

### Step 3 - Add one vertical runtime slice

Implement one ordinary card with two ordered actions and one intervening reaction
test. This proves:

- declaration and card disposition;
- one-step-at-a-time resolution;
- nested reaction and resume;
- final zone transition.

Do not implement all card types before this slice passes.

### Step 4 - Add persistent-card bookkeeping

Implement one Status and one Response to prove:

- Status remains face up;
- Response begins face down and is discarded after use;
- once-per-trigger or once-per-turn tracking;
- expiration at turn end.

### Step 5 - Reassess structure

Classify a representative sample from all six countries and Total War. Promote
only repeated handler concepts into structured trigger, cost, target, or effect
descriptors.

## Tests required by the refactor

Identity:

- two instances may share one definition but remain independently addressable;
- moving one instance between zones does not move the other;
- a continuing modifier identifies its exact source instance.

Definitions:

- ability IDs are unique within a card;
- handler keys are non-blank;
- definitions and instances are immutable.

Runtime:

- ordered actions resume after a nested reaction;
- a skipped optional/impossible benefit does not skip later effects;
- costs are paid before effects;
- a cancelled declared Bolster does not resolve its text;
- a Status and Response follow different final zone transitions;
- usage limits reset or expire at the correct boundary.

Information boundaries:

- an observation exposes counts but not opponent hand or face-down Response
  identities;
- instance identity does not accidentally reveal hidden definition identity.

## Non-goals

This proposal intentionally does not:

- roll back the existing map, board, adjacency, or immutable-state work;
- encode all card text as data;
- introduce an event-sourcing framework;
- optimise state storage for Monte Carlo search;
- implement the full reaction engine;
- change `CardType`;
- update `PLAN.md` before the design is accepted.

## Acceptance criteria

The design is ready for implementation when:

1. A card definition and a physical card instance have distinct typed IDs.
2. Every card zone contains instance IDs.
3. One card can expose multiple independently activatable abilities.
4. Handlers cannot mutate game state directly.
5. Ordered resolution can pause for a reaction and resume.
6. Status, Response, Event, Bolster, and Air Power lifecycles can be represented
   without special-casing identity.
7. No general card DSL is required for the first vertical slice.

## Recommendation

Approve the forward migration above and begin with Step 1. Do not reset or revert
the existing commits: the current code is a useful baseline, and the incompatibility
is narrow enough to correct with typed-ID and zone-element migrations.
