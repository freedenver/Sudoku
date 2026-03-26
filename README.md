# Sudoku Desktop App

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![UI](https://img.shields.io/badge/UI-Tkinter-informational.svg)](https://docs.python.org/3/library/tkinter.html)
[![Platform](https://img.shields.io/badge/platform-desktop-lightgrey.svg)](#)

A bilingual desktop Sudoku application built with Python and Tkinter.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Localization](#localization)
- [Architecture](#architecture)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Changelog](#changelog)
- [License](#license)

## Overview

This project provides a fully local Sudoku experience with puzzle generation,
solving assistance, detailed explanation steps, and practical desktop UX features.

## Features

- Puzzle generation by difficulty (`Easy`, `Medium`, `Hard`)
- Light/Dark theme switch
- UI scaling options (`90%`, `100%`, `110%`, `125%`)
- Chinese/English interface switching
- Right-click one-shot candidate input mode
- Number highlighting for same digits
- Conflict highlighting for row/column/box violations
- Undo/Redo support (`Ctrl+Z` / `Ctrl+Y`)
- Timer and board status feedback
- Hint (one logical step)
- Step-by-step solving explanation
- Reveal full answer with explanation
- Custom puzzle input and validation (including uniqueness check)

## Project Structure

- `Soduku.py`: main application entry point and all core logic
- `docs/ARCHITECTURE.md`: architecture notes and extension points
- `CONTRIBUTING.md`: contribution workflow
- `CHANGELOG.md`: notable updates

## Requirements

- Python 3.10+
- Tkinter (usually included with standard Python installers on Windows/macOS)

## Quick Start

```bash
python Soduku.py
```

## Usage

- Left click a cell: select cell
- Number key / number pad button: place value or highlight digit
- Right click a cell: enable one-shot candidate input for that cell
- `Backspace` / `Delete` / `0`: clear selected cell
- `Ctrl+Z`: undo
- `Ctrl+Y`: redo

### Candidate Input (Current Behavior)

Candidate marks use one-shot right-click flow (no persistent toggle button):

1. Right-click target cell
2. Input one digit to add/remove candidate
3. Candidate mode auto-exits after that single input

## Localization

Runtime language switching is supported:

- Chinese (`中文`)
- English (`English`)

UI labels, status messages, and solving explanation text are localized.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for implementation layers,
data flow, and extension points.

## Roadmap

- Persist game state to local file
- Best-time leaderboard by difficulty
- Optional auto-candidate generation/cleanup
- Additional advanced solving techniques

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, standards, and PR checklist.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for recent and upcoming changes.

## License

No license file is currently included. Add a `LICENSE` file if you want explicit open-source licensing.
