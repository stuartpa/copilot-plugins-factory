# copilot-plugins-factory

An agentic software factory for Microsoft 365 Copilot plugins. Daily use of a plugin produces feedback; feedback becomes a GitHub issue; the GitHub Copilot coding agent implements it with a regression test; CI validates and packages the skill; a version bump on `main` publishes a release. The human in the loop uses the plugins, notices friction and states intent.

Skills today. MCP tools and agents when the plugin surface supports them.

## The loop

```
use plugin in Copilot ──► "dev feedback <plugin>: ..." ──► GitHub issue (captured)
        ▲                                                        │
        │                                              Copilot coding agent (dispatched)
install .zip (installed)                                         │
        ▲                                                        ▼
GitHub release v<x.y.z> (released) ◄── plugin-release.yml ◄── PR green, merged, version bumped
```

The four states, `captured → dispatched → released → installed`, are never blurred: each is reported with the URL that proves it. See `skills/copilot-plugin-dev/references/feedback-contract.md`.

## What lives here

| Path | Purpose |
|---|---|
| `scripts/validate_skill.py` | Package rules E1-E9: SKILL.md at root, lowercase name, front matter, no personal or tenant data, no junk, version consistency |
| `scripts/build_skill_zip.py` | Deterministic `.zip` with SKILL.md at the archive root, named `<name>-<version>.zip` |
| `scripts/changelog_section.py` | Turns the `## <version>` section of CHANGELOG.md into release notes |
| `scripts/render_registry.py` | Renders `plugins.yaml` into the registry the dev skill ships with |
| `scripts/manifest.py` | Reader for the flat `plugin.yaml` / `plugins.yaml` formats (stdlib only) |
| `evals/run_evals.py` | Runs `evals/*.yaml` in a plugin repo; `script` evals run now, `llm` evals are reported as skipped until a model runner exists |
| `.github/workflows/plugin-ci.yml` | Reusable: validate, unit test, eval, package, upload artifact |
| `.github/workflows/plugin-release.yml` | Reusable: release when `plugin.yaml` version has no tag yet |
| `.github/workflows/plugin-feedback.yml` | Reusable: label new issues, acknowledge, optionally assign the Copilot coding agent |
| `skills/copilot-plugin-dev/` | The factory's own skill: `dev feedback / bug / fix / status / releases / upgrade / rollback / health` |
| `templates/plugin/` | Starting layout for a new plugin repository |
| `plugins.yaml` | Registry of plugins built by this factory |

## Onboard a plugin repository

1. Copy `templates/plugin/` into the repository; rename `skills/example-skill` to the skill name (lowercase kebab-case). Fill in `plugin.yaml`, `SKILL.md`, `README.md`, and the `plugin_id` / `skill_dir` values in `.github/workflows/*.yml` and the issue template title.
2. Add the plugin to `plugins.yaml` here and run `python scripts/render_registry.py`.
3. Repository settings, once: **Settings → Copilot → Coding agent** enabled; **Settings → Actions → General → Workflow permissions**: read and write (needed for releases).
4. Push. `ci` runs on every PR; a merge to `main` with a new `version` creates `v<version>` and a release with the `.zip`.

## One-time factory settings

- **Private factory.** Plugin repos call workflows from this repository. While it is private, either make it public (nothing personal lives here; the denylist is a secret) or set **Settings → Actions → General → Access** to *Accessible from repositories owned by the user* and add a `FACTORY_TOKEN` secret (read access to this repo) in each plugin repository.
- **`FACTORY_DENYLIST`** secret in each plugin repository (and here): comma-separated terms that must never appear in a package, such as names, aliases and internal codenames. The validator fails the build if one appears.
- **`COPILOT_ASSIGN_TOKEN`** secret (optional): fine-grained PAT of a user with Copilot, scoped to the repo with *Issues: write*, so issues opened in GitHub are handed to the coding agent automatically. Issues created from Copilot Chat via the dev skill are assigned directly and do not need it.

## Local use

```
python -m unittest discover -s tests -v
python scripts/validate_skill.py --skill skills/copilot-plugin-dev --manifest plugin.yaml
python scripts/build_skill_zip.py --skill skills/copilot-plugin-dev --manifest plugin.yaml
python evals/run_evals.py --plugin templates/plugin
```

Python 3.12, standard library only. Tests and evals must run with nothing installed.

## Install, upgrade or rollback

For an upgrade, download the new `<name>-<version>.zip` release asset; for a rollback, use the previous release ZIP instead.

1. In Microsoft 365 Copilot, open **Plugins**, open the skill, and select **Edit** (Agent & Skill Builder).
2. Select **Upload and replace** and upload the release ZIP. Check that the **Instructions** pane shows the expected `Plugin version:` line.
3. Select **Update** (top right) and wait for confirmation.
4. Close the builder, refresh Plugins (Ctrl+F5), and check the details page shows the expected version.
5. In a new chat, ask `"<skill-name> what version are you?"` and confirm the expected version.

For a first install, use **Plugins → Add → Upload**, then refresh and confirm exactly one entry is present and switched on.

## Known limits

- Installing or upgrading a skill in Microsoft 365 Copilot is a manual upload; no supported API has been found for it. Delete may not remove the entry, and the details page can show stale instructions until **Update** is selected and the page is refreshed.
- `llm` evals need a model runner. Until one is configured the suite reports them as skipped rather than passed.
- Reusable workflows pin `@main` of this repository; plugins get factory improvements immediately, so factory changes must pass this repository's CI first.

## Status

v0.1.3. First consumers: `activation-energy` (onboarded), `copilot-plugin-dev` (this repository). `tthp`, `simul` and `3h-7dof` are pending onboarding. MIT licence.
