# QMG AI

A rules engine and AI opponent for Quartermaster General: 2nd Edition.

## Goals

- Implement a deterministic and testable rules engine
- Support complete base-game play
- Provide rule-based and search-based AI opponents
- Support self-play and parameter optimization
- Eventually provide a web interface

## Current Status

Milestone 0: Project initialization

## Architecture

- `domain`: game concepts and immutable data structures
- `engine`: legal actions and state transitions
- `ai`: evaluation and search
- `data`: maps, cards, and scenarios
- `tests`: rules and regression tests