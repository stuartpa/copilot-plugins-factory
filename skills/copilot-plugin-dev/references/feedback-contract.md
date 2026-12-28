# Feedback contract

Every piece of feedback becomes one GitHub issue in the plugin's repository, written so that a coding agent can act on it without asking questions.

## Title

`[feedback] <plugin-id>: <one-line summary in the user's words, sanitised>`

## Labels

- `feedback` (always)
- `plugin:<plugin-id>`
- `type:bug` | `type:improvement` | `type:idea`
- `severity:blocking` | `severity:annoying` | `severity:minor` (bugs only)

## Body

```markdown
## Plugin
<plugin-id> — installed version <x.y.z or unknown>

## What happened
<observed behaviour, sanitised; include the user's command or phrasing>

## What I expected
<expected behaviour>

## Context
<how to reproduce, data shape involved (never the data itself), surface: Chat / Cowork / mobile>

## Acceptance
- [ ] Behaviour matches "What I expected"
- [ ] A regression test or eval fails before the change and passes after
- [ ] plugin.yaml version bumped, CHANGELOG.md updated, SKILL.md `Plugin version` line matches
- [ ] Existing user data files are unaffected

Captured via copilot-plugin-dev on <YYYY-MM-DD>.
```

## Sanitisation checklist

Before the issue leaves the conversation, remove or replace:

- Names of people other than the user → `<person>`
- Email addresses → removed
- SharePoint, OneDrive, Teams and other tenant URLs → `<link>`
- Internal project, customer and document names → `<project>`, `<customer>`, `<document>`
- Quoted content from the user's files, chats or meetings → one-line neutral description

Keep: the plugin command used, the observed and expected behaviour, counts and shapes (for example "a register with 40 rows"), the installed version.

## State transitions

`captured` (issue exists) → `dispatched` (agent assigned or PR open) → `released` (GitHub release with `.zip` asset) → `installed` (user confirms the version). Each transition is reported with the URL that proves it.
