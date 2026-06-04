---
name: additive-nonbreaking-changes
description: User wants codebase improvements to be additive and non-breaking
metadata:
  type: feedback
---

When improving this project's codebase, the user wants changes to be **additive and non-breaking** ("improve code base and also it should not violate the codebase"). Prefer appending new functions/files and adding output lines over modifying or restructuring existing working code.

**Why:** This is a university mini-project (EC6204) being prepared for a viva; the existing code already produces correct, verified results, and the user does not want regressions.

**How to apply:** Add new metrics/tests as new functions or new files; verify existing behavior is unchanged after edits (run `python verify.py` and `python main.py`). Avoid Unicode chars like ✓/✗ in console prints — the Windows console uses cp1252 and crashes on them.
