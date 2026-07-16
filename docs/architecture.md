# Architecture

## Purpose

This project implements a deterministic rules engine and AI opponent for
Quartermaster General: WW2 — Second Edition.

The base game is implemented first, while the architecture must allow the
Total War expansion to be added without rewriting the core engine.

## Design Principles

1. The rules engine is authoritative.
2. Game state transitions are deterministic.
3. Game state objects should be immutable where practical.
4. AI code must not contain game rules.
5. AI must only access information legally visible to the acting country.
6. Expansion rules must extend or replace base rules through a ruleset.
7. Card text is represented by structured effects and specialised handlers.

## Package Responsibilities

### `qmg.domain`

Defines game concepts and state representations.

Examples:

- teams
- countries
- spaces
- pieces
- cards
- turns
- commands
- events
- effects
- game state

This package must not depend on `qmg.rules`, `qmg.cards`, or `qmg.ai`.

### `qmg.rules`

Implements the rules of the game.

Examples:

- legal action generation
- adjacency
- straits
- supply
- building
- battling
- scoring
- turn progression
- reaction timing

Rules receive state and commands, and produce validated effects or new states.

### `qmg.cards`

Defines card metadata and card-specific behaviour.

Simple cards should use reusable effect primitives.

Cards whose behaviour cannot be expressed safely with primitives may use
specialised Python handlers.

### `qmg.ai`

Implements decision-making.

Examples:

- observations
- action selection
- heuristic evaluation
- Monte Carlo search
- ISMCTS
- self-play

AI code may query the public rules API, but must not directly modify game state.

### `qmg.serialization`

Loads and validates maps, cards, scenarios, and saved games.

### `qmg.cli`

Provides a text interface for development and debugging.

## Core Execution Model

The engine follows this conceptual flow:

```text
Command
    ↓
Legality validation
    ↓
Effect generation
    ↓
Event emission
    ↓
Reaction window
    ↓
Effect resolution
    ↓
New GameState
Example:

Play Land Battle
    ↓
Validate target
    ↓
Create Battle effect
    ↓
Emit PieceAboutToBeRemoved event
    ↓
Offer eligible reactions
    ↓
Resolve reactions
    ↓
Remove or preserve the target
State and Definitions

Static definitions and mutable match state are separate.

Static definitions include:

country definitions
space definitions
map connections
card definitions
piece limits
ruleset configuration

Match state includes:

current round
current country
current step
pieces on the board
hands and decks
cards on the table
discard piles
victory points
temporary effects
reaction stack
Rulesets

A ruleset describes which rules are active.

The base ruleset contains:

Play
Supply
Victory
Discard
Draw

The Total War ruleset adds or replaces:

Air Step
Air Forces
Air Power cards
Bolster cards
France
China
modified setup
modified discard rule
modified Reallocate Resources rule

Expansion behaviour must not be implemented through scattered checks such as:

if total_war:
    ...

Instead, rules are selected through ruleset configuration and registered rule
handlers.

Information Boundaries

The authoritative GameState contains all hidden information.

An AI or human client receives an Observation derived from that state.

GameState
    ↓ observe(country)
Observation

An observation may include:

all board pieces
public scores
public Status cards
visible discard information
the acting country's own hand
counts of opponents' hidden cards

It must not reveal:

opponents' hands
face-down Response identities
hidden deck order

Search algorithms create sampled possible states from an observation rather
than reading hidden information directly.

Dependency Direction

Allowed dependency direction:

domain
  ↑
rules ← cards
  ↑
serialization
  ↑
cli

ai → rules public API
ai → domain observations

Forbidden dependencies include:

domain → rules
domain → ai
rules → ai
Initial Scope

The first playable implementation supports only the base game:

six countries
Armies and Navies
map adjacency and straits
supply
basic card types
turn sequence
scoring and victory

Total War is not implemented initially, but its requirements constrain the
architecture.