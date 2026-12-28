# Instructions for coding agents working on the factory

Standing objective: keep the factory a small, reliable path from plugin feedback to an installable release. Every script here runs in every plugin's CI, so a regression here breaks every plugin. Prefer deleting scaffolding over adding it.

## Constraints

- Python 3.12, standard library only. No `pip install` in scripts, tests or workflows.
- `plugin.yaml` and `plugins.yaml` are read by `scripts/manifest.py`, a deliberate subset of YAML (flat `key: value`; a list of flat mappings for the registry). Do not introduce nesting or multi-line values.
- Every rule in `validate_skill.py` has a code (E1-E9), a docstring line and a test. Add all three when adding a rule, and record the failure that motivated it in the CHANGELOG.
- `skills/copilot-plugin-dev/references/registry.md` is generated. Edit `plugins.yaml`, then run `python scripts/render_registry.py`. CI fails if they differ.
- The reusable workflows must keep working for callers that pass only `skill_dir`. New inputs need defaults.
- No personal data, email addresses, tenant URLs or real names of third parties anywhere. The denylist is supplied by secret, never committed.

## Every change

1. `python -m unittest discover -s tests -v` passes.
2. `python scripts/validate_skill.py --skill skills/copilot-plugin-dev --manifest plugin.yaml` passes.
3. If the shipped skill or a workflow changed behaviour: bump `version` in `plugin.yaml`, add a `## <version> - <date>` section to `CHANGELOG.md`, update `Plugin version:` in `skills/copilot-plugin-dev/SKILL.md`.
4. Keep `README.md` tables in step with the files that exist.
5. PR description: what plugin owners will notice, in two sentences.

## Things that have actually gone wrong

Skill `name` not lowercase. SKILL.md not at the ZIP root. Personal and tenant data leaking into a shareable package. A save reported as done when it was not. Existing user data lost on upgrade. Each is a validator rule or a skill rule now; do not remove them.
