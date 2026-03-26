# Architecture

## Overview

The project is implemented as a single-file desktop app (`Soduku.py`) using Tkinter.

Main layers:

1. Sudoku core logic
- Board creation and cloning
- Validation rules (row/column/box)
- Backtracking solver
- Puzzle generation with uniqueness checks

2. Solver explanation layer
- Candidate extraction
- Logical step generation
- Advanced trial branch reasoning with detail text

3. UI layer (`SudokuApp`)
- Top controls (language, difficulty, game actions, theme, scale)
- 9x9 board rendering
- Number pad and operation buttons
- Status and explanation panel

4. Interaction/state layer
- Selection/highlight handling
- One-shot candidate input via right click
- Undo/redo snapshots
- Timer lifecycle
- Localization and theme switching

## Data Flow

1. User action (mouse/keyboard) updates state.
2. State mutation methods optionally push undo snapshots.
3. Board and step panel re-render from current state.
4. Status message reflects latest action/result.

## Key Types

- `Step`: one explainable solve action.
- `Snapshot`: undo/redo state package.

## Extension Points

- Add additional solving techniques in `next_logical_step`.
- Add persistent storage for game state and best records.
- Split monolithic file into modules (`core`, `solver`, `ui`, `i18n`).
