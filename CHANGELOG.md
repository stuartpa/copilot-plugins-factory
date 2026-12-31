# Changelog

All notable changes to the factory and its `copilot-plugin-dev` skill. Versions follow MAJOR.MINOR.PATCH. The `## <version>` section is used verbatim as the GitHub release notes.

## 0.1.3 - 2026-12-31

- Upgrade and rollback through Edit → Upload and replace, save with Update, and verify the refreshed details page and a new chat.
- Release notes include the replacement and first-install steps; releases publish only the versioned ZIP asset.

## 0.1.2 - 2026-12-28

- Update the registry for the onboarded TTHP, Simul and 3h-7dof plugins, including Simul's skill directory.
- Preserve `#` in quoted manifest values so registry onboarding notes retain PR references.

## 0.1.1 - 2026-12-28

- Upgrade and rollback guidance removes the old skill before uploading and verifies the single enabled copy and its version.
- Plugin templates support manual main-branch releases and include packaged version notes.

## 0.1.0 - 2026-12-28

- Factory scaffold: skill validator (rules E1-E9), deterministic ZIP packaging, changelog-driven release notes, eval runner, plugin registry.
- Reusable GitHub Actions workflows: `plugin-ci.yml`, `plugin-release.yml`, `plugin-feedback.yml`.
- `copilot-plugin-dev` skill: dev feedback / bug / fix / status / releases / upgrade / rollback / health.
- `templates/plugin`: starting layout for a new plugin repository.
