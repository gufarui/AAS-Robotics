"""Count the dictionary changes a new case needs.

Builds the case against the current dictionary. Each vocabulary violation (an enum value or task
class that is missing) is recorded, added to an in-memory copy of the vocabulary, and the build is
retried. A structural violation (an element path the dictionary does not define) stops the loop,
because it needs a design decision rather than a new term.
"""

from __future__ import annotations

import re
from contextlib import contextmanager

from . import schema
from .builder import SchemaViolation, build


@contextmanager
def _patched_vocab():
    enums = {k: tuple(v) for k, v in schema.ENUMS.items()}
    tasks = dict(schema.TASKS)
    try:
        yield
    finally:
        schema.ENUMS.clear(); schema.ENUMS.update(enums)
        schema.TASKS.clear(); schema.TASKS.update(tasks)


def required_changes(shells: list[dict], max_iter: int = 50) -> tuple[list[dict], bool]:
    """Return (changes, built). Each change: {kind, vocabulary, term, where}."""
    changes: list[dict] = []
    with _patched_vocab():
        for _ in range(max_iter):
            try:
                build(shells)
                return changes, True
            except SchemaViolation as e:
                m = re.match(r"(.+): '(.+)' not in enum (\w+)", str(e))
                if m:
                    where, term, enum = m.groups()
                    changes.append({"kind": "vocabulary", "vocabulary": enum, "term": term, "where": where})
                    schema.ENUMS[enum] = schema.ENUMS[enum] + (term,)
                    continue
                changes.append({"kind": "structure", "vocabulary": None, "term": None, "where": str(e)})
                return changes, False
            except KeyError as e:
                term = e.args[0]
                changes.append({"kind": "vocabulary", "vocabulary": "TASKS", "term": term,
                                "where": "Capability.supplementalSemanticId"})
                schema.TASKS[term] = schema.proj(f"task/{term}")
        return changes, False
