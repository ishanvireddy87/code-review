"""Review comment categories and the team's HIDDEN taste profile.

The hidden profile is only used by the simulated human reviewer. The agent never
reads it: it has to learn these preferences from feedback stored in memory.
"""
from __future__ import annotations

CATEGORIES: dict[str, str] = {
    "missing_tests": "new or changed logic has no tests",
    "magic_numbers": "unexplained numeric or string literals",
    "error_handling": "missing or sloppy error handling (bare except, unchecked failures)",
    "debug_prints": "leftover print/debug statements",
    "formatting": "whitespace, quotes, trailing commas (the formatter's job)",
    "line_length": "lines longer than 88 characters",
    "import_order": "import ordering or grouping",
    "docstrings_private": "missing docstrings on private/internal helpers",
    "naming_scripts": "naming-style nitpicks in one-off scripts",
    "type_hints": "missing type hints",
}

# category -> (accepted by the team?, reason the reviewer gives)
HIDDEN_PROFILE: dict[str, tuple[bool, str]] = {
    "missing_tests": (True, "Yes, we block merges without tests."),
    "magic_numbers": (True, "Good catch, name your constants."),
    "error_handling": (True, "Production failures come from here, keep flagging this."),
    "debug_prints": (True, "Never ship debug prints."),
    "formatting": (False, "We run black in CI, do not comment on formatting."),
    "line_length": (False, "The formatter handles line length."),
    "import_order": (False, "isort runs automatically, ignore import order."),
    "docstrings_private": (False, "We only document public APIs, skip private helpers."),
    "naming_scripts": (False, "It is a throwaway script, naming does not matter."),
    "type_hints": (False, "We are not enforcing type hints yet."),
}
