# Instructions for coding agents

Standing objective: continuously improve this Microsoft 365 Copilot plugin from real usage feedback. Keep its behaviour specification true, protect the user's existing data, turn every reproducible bug into a regression test or eval, and produce validated, versioned releases. Prefer deleting scaffolding over adding it.

## Layout

- `skills/<name>/SKILL.md`: the skill. Front matter `name` must be lowercase kebab-case and equal the folder name. The body must contain `Plugin version: <version>` matching `plugin.yaml`.
- `skills/<name>/scripts/`: deterministic helpers (Python 3.12, standard library only).
- `skills/<name>/references/`, `assets/`: material the skill reads at run time.
- `tests/`: `python -m unittest discover -s tests -v` must pass.
- `evals/*.yaml`: functional evals run by the factory (`kind: script` run in CI; `kind: llm` are recorded, not yet run).
- `fixtures/`: synthetic data for tests and evals. Never real user data.

## Every change

1. Read the open issue fully; it follows the feedback contract (What happened / What I expected / Acceptance).
2. Add a test or eval that fails before your change and passes after.
3. Keep `SKILL.md` instructions short and imperative; move detail into `references/`.
4. Bump `version` in `plugin.yaml` (patch for fixes, minor for new behaviour), add a `## <version> - <date>` section to `CHANGELOG.md`, and update the `Plugin version` line in `SKILL.md`.
5. Never add personal data, email addresses, tenant URLs or real names of people to any file. CI rejects them.
6. Run the factory validator before opening the PR when you can:
   `git clone https://<scrubbed-url-domain>/stuartpa/copilot-plugins-factory .factory && python .factory/scripts/validate_skill.py --skill skills/<name> --manifest plugin.yaml`
7. Describe in the PR what the user will notice, in two sentences.

## Data compatibility

User data lives outside the package (register files in the user's storage). If a change alters a file format, say so in the CHANGELOG under **Data**, and make the skill read the old format too.
