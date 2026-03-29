# AGENTS.md

This file contains guidelines for agentic coding assistants working on the tax-doc-renamer project.

## Project Overview

Single-file Python CLI tool (`tax-file-renamer.py`) for renaming tax documents according to a standardized naming convention. Uses standard library only (argparse, glob, os, shutil, pathlib, re).

## Build/Lint/Test Commands

### Pre-commit Hooks (Recommended)
```bash
pre-commit run -a          # Run all hooks on all files
pre-commit run              # Run on staged files only
pre-commit install          # Install git hooks
```

### Individual Tools
```bash
flake8 tax-file-renamer.py     # Lint Python code (79 char line length)
autopep8 tax-file-renamer.py    # Format to PEP 8
isort tax-file-renamer.py       # Sort imports
pyupgrade --py312-plus tax-file-renamer.py  # Upgrade to Python 3.12+ syntax
```

### Testing
No test suite currently exists. When adding features:
- Manually test the script with sample files
- Verify file operations (copy/move) work correctly
- Test edge cases: missing files, existing targets, invalid inputs

## Code Style Guidelines

### PEP 8 Compliance
- Follow PEP 8 standard
- Maximum line length: 79 characters (enforced by flake8)
- Use 4 spaces for indentation (no tabs)
- No trailing whitespace (enforced by pre-commit)
- Files must end with newline (enforced by pre-commit)

### Imports
- Standard library imports only
- Sort imports with isort
- Group order: stdlib
- No third-party dependencies

### Naming Conventions
- **Module constants:** UPPER_CASE (e.g., `NAMING_PATTERNS`, `FIELD_PROMPTS`)
- **Functions:** snake_case (e.g., `get_user_input`, `parse_basename`)
- **Variables:** snake_case
- **Arguments:** snake_case

### Type Hints
Not currently used in the codebase. Optional to add, but if added:
- Use Python 3.12+ syntax
- Keep it simple, avoid complex generic types

### Functions
- Small, focused functions (< 50 lines preferred)
- Clear, descriptive names
- Use docstrings for complex logic (docstring must be first in module)
- Return False on error, True on success

### Error Handling
- Print error messages to stdout (current convention)
- Include helpful context in error messages (e.g., file paths)
- Return False on failure to allow caller to handle
- Use `try/except` for expected errors (ValueError, IndexError, etc.)
- Handle KeyboardInterrupt and EOFError gracefully in main()

### Comments
- Minimal inline comments
- Only explain complex logic, not obvious code
- No docstrings unless function is complex or public API

### String Formatting
- Use f-strings for variable interpolation
- Single quotes for strings, double quotes for strings containing single quotes
- Escape backslashes appropriately in f-strings: `f\"Error: file at \\\'{path}\\\'\"`

### Constants
- Define configuration at module level (e.g., `NAMING_PATTERNS`, `FIELD_PROMPTS`)
- Use dictionaries for structured data
- Keep immutable data in constants

### File Operations
- Use `shutil.move()` for moving files
- Use `shutil.copy2()` for copying (preserves metadata)
- Check `os.path.exists()` before operations
- Create directories with `os.makedirs(path, exist_ok=True)`
- Use `Path` from pathlib for path manipulation

## Commit Guidelines

Use the git-commit skill (if available) for commit message formatting:
- Atomic commits (each commit independently applicable)
- Single-line preferred: `file.py: description`
- Multi-line format when needed with bullet points
- Line length ≤ 79 characters
- No attribution

## Adding New Form Types

To add support for a new tax form:
1. Add entry to `NAMING_PATTERNS` with "format" and "fields" keys
2. Add field prompts to `FIELD_PROMPTS` if introducing new fields
3. Add detection patterns to `detect_form()` function
4. Add form to README.md supported types list
5. Add form to 2025-tax-document-naming-convention.md spec if needed

## Interactive Design

The script is designed for interactive use:
- Prompt users for input, don't assume values
- Provide clear defaults in prompts: `[default value]`
- Allow empty input to accept defaults
- Confirm destructive operations (move, rename)
- Show progress and status messages
