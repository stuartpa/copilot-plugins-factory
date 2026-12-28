# Plugin registry

Generated from `plugins.yaml` in the factory repository by `scripts/render_registry.py`. Do not edit by hand.

Factory repository: `stuartpa/copilot-plugins-factory`

| id | display_name | repo | skill_dir | status | notes |
|---|---|---|---|---|---|
| tthp | TTHP | stuartpa/tthp | skills/tthp | pending-onboarding | Confirm which repository holds the TTHP skill currently uploaded to Copilot before onboarding. |
| simul | Simul | stuartpa/simul | skills/simul | pending-onboarding | Private repo; layout to be aligned with templates/plugin. |
| 3h-7dof | 3 Horizons and 7 Degrees of Freedom | stuartpa/3h-7dof | skill/3h-7dof | pending-onboarding | Has its own ci.yml and build script; switch to the factory workflows. |
| activation-energy | Activation Energy | stuartpa/activation-energy | skills/activation-energy | onboarded | First plugin created from templates/plugin. |
| copilot-plugin-dev | Copilot Plugin Dev | stuartpa/copilot-plugins-factory | skills/copilot-plugin-dev | onboarded | The factory's own feedback and release skill; ships from this repository. |

Status values: `onboarded` (uses the factory workflows), `pending-onboarding` (repository exists, not yet wired), `planned`.
