# Contributing Guide

Thanks for your interest in improving this Sudoku app.

## Development Setup

1. Install Python 3.10+.
2. Ensure Tkinter is available in your Python distribution.
3. Clone the repository and run:

```bash
python Soduku.py
```

## Coding Standards

- Follow PEP 8 style where practical.
- Keep changes focused and minimal.
- Prefer clear naming and small methods.
- Add/maintain English comments for non-obvious logic.

## Pull Request Checklist

- [ ] App starts successfully (`python Soduku.py`)
- [ ] No syntax errors (`python -m py_compile Soduku.py`)
- [ ] New/changed features are documented in `README.md`
- [ ] User-visible behavior changes are explained in PR description

## Commit Message Suggestions

Use concise, action-oriented messages, for example:

- `feat: add bilingual difficulty sync`
- `fix: correct right-click candidate behavior`
- `docs: update usage and shortcuts`

## Issue Reporting

When filing an issue, include:

- OS and Python version
- Steps to reproduce
- Expected behavior
- Actual behavior
- Screenshot/video (if UI-related)
