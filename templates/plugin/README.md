# <Plugin display name>

<One paragraph: what this Microsoft 365 Copilot plugin does for its user.>

Built and released by [copilot-plugins-factory](https://<scrubbed-url-domain>/stuartpa/copilot-plugins-factory).

## Install

1. Download the `.zip` from the latest [release](../../releases/latest).
2. For an upgrade, in Microsoft 365 Copilot open **Plugins**, remove the existing copy of the skill, refresh and confirm it is gone. Skip this step for a first install.
3. Upload the new ZIP once.
4. Refresh and confirm exactly one entry remains and is switched on.
5. In a new chat, ask `"<skill-name> what version are you?"` and confirm it reports the release version.

Your data files are kept in your own storage and are not part of the package; upgrading does not touch them.

## Use

| Say | It does |
|---|---|
| "..." | ... |

## Feedback

Say `dev feedback <plugin-id>: <what should change>` in Copilot Chat (requires the `copilot-plugin-dev` skill), or open a [feedback issue](../../issues/new/choose). Every issue can be assigned to the Copilot coding agent; a green PR merged to `main` with a version bump produces a new release automatically.

## Develop

```
python -m unittest discover -s tests -v
git clone https://<scrubbed-url-domain>/stuartpa/copilot-plugins-factory .factory
python .factory/scripts/validate_skill.py --skill skills/<name> --manifest plugin.yaml
python .factory/evals/run_evals.py --plugin .
python .factory/scripts/build_skill_zip.py --skill skills/<name> --manifest plugin.yaml
```

Layout, conventions and the release rules are in `AGENTS.md`.
