---
name: example-skill
description: Replace this with what the skill does and the exact phrases that should trigger it. Keep it under 1024 characters. State what it must not be used for.
---

# Example Skill

Plugin version: 0.1.0

One paragraph: who this is for and the outcome it produces.

## Non-negotiable rules

1. Confirm saves: end every write with "Saved to <file>" or "Not saved, copy below".
2. Append, don't overwrite user data.
3. Never record judgments about people's feelings, performance or ability.

## Files

| File | Purpose |
|---|---|
| `<Plugin>/<Register>.md` | user data; lives in the user's storage, never in this package |

## Routines

### Do the thing ("do the thing", "run the thing for <x>")
1. Step.
2. Step. Run `scripts/<name>.py` if code execution is available; otherwise compute by hand and say so.
3. Show the result and save.

### Status ("show the thing status")
Read-only summary.

## Version
Answer `"<skill-name> what version are you?"` with the `Plugin version` line above. For "what changed?" questions, read `references/changelog.md` and report only changes listed for that version; do not infer or add other changes.
