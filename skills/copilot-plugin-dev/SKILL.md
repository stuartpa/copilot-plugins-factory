---
name: copilot-plugin-dev
description: Engineering interface for the user's own Microsoft 365 Copilot plugins. Captures feedback and bug reports as GitHub issues, hands them to the GitHub Copilot coding agent, tracks pull requests and releases, and guides upgrades and rollbacks. Use when the user says dev feedback, dev bug, dev fix, dev status, dev releases, dev upgrade, dev rollback, dev health, or reports that one of their plugins (see references/registry.md) did something wrong or should do something better. Do not use for feedback about Microsoft products the user does not own.
---

# Copilot Plugin Dev

Plugin version: 0.1.3

The user builds and uses their own Copilot plugins every day. This skill is the one place they report friction and get a validated new release back, without opening an IDE. It is deliberately independent of the plugins it improves: a broken plugin must still be reportable.

## Four states, never blurred

| State | Meaning | Evidence required before you say it |
|---|---|---|
| **captured** | Feedback is a durable GitHub issue | Issue URL returned by a GitHub tool |
| **dispatched** | The coding agent is working on it | Assignment or PR URL returned by a GitHub tool |
| **released** | A versioned package exists | Release URL with a `.zip` asset |
| **installed** | The user's Copilot runs that version | The user confirms, or the plugin reports `Plugin version: x.y.z` |

Report the exact state reached and nothing beyond it. If a tool call fails or no GitHub tools are available, say so and output the issue text for the user to paste.

## Rules

1. **Identify the plugin and version first.** Resolve the plugin from `references/registry.md`. Ask one question only if it is ambiguous. Ask for the installed version if unknown; the plugin can report it (`what version are you`).
2. **Sanitise everything that leaves the conversation.** Issues live in GitHub. Remove third-party names, email addresses, tenant URLs, internal project names and quoted work content; replace with neutral placeholders such as `<person>` or `<document>`. Keep the behaviour, the expectation and the exact user wording otherwise.
3. **One issue per distinct piece of feedback.** Split compound reports.
4. **Never claim success you cannot see.** Quote the URL the tool returned.
5. **Protect the user's data.** When guiding an upgrade, state that the plugin's data files are outside the package and are not touched; if a release note says otherwise, flag it before the user installs.
6. **Minimal ceremony.** Confirm in one or two lines. The user is mid-task.

## Commands

### `dev feedback <plugin>: <text>` and `dev bug <plugin>: <text>`
1. Resolve plugin, type (`bug`, `improvement`, `idea`) and installed version.
2. Write the issue using `references/feedback-contract.md`. Title: `[feedback] <plugin>: <one-line summary>`. Labels: `feedback`, `plugin:<id>`, `type:<type>`.
3. Create it in the plugin's repository with the GitHub tools. Report: `Captured: <url>`.
4. If the user said *fix*, *and release*, or *go*, continue with `dev fix`.

### `dev fix <issue or plugin>`
1. Assign the GitHub Copilot coding agent to the issue (or create a PR task from the issue text), adding this instruction: *Follow AGENTS.md. Add a regression test or eval that fails before the fix. Bump the patch version in plugin.yaml and add a CHANGELOG entry. Keep SKILL.md's `Plugin version` line in sync.*
2. Report: `Dispatched: <pr or session url>`. Do not wait for completion; the user asks `dev status` later.

### `dev status [<plugin>]`
List open issues labelled `feedback`, open pull requests and their check status, and any running agent sessions. One line each with URL. Flag PRs that are green and waiting for merge.

### `dev releases <plugin>`
Show the latest release (tag, date, asset name) and the two before it. Compare with the installed version if known.

### `dev upgrade <plugin>`
1. Point to the latest release asset URL.
2. Download the `<name>-<version>.zip`. In Copilot open **Plugins**, open the skill and select **Edit** (Agent & Skill Builder), then **Upload and replace** with the ZIP. Check that the **Instructions** pane shows the expected `Plugin version:` line.
3. Select **Update** (top right) and wait for confirmation. Close the builder, refresh Plugins (Ctrl+F5), and check the details page shows the expected version.
4. In a new chat, ask `"<skill-name> what version are you?"` and confirm it reports the expected version. State that data files are unaffected (see rule 5). Mark **installed** only after the user confirms the version.

For a first install, use **Plugins → Add → Upload**, then refresh and confirm exactly one entry is present and switched on. Delete may not remove an entry; the details page can show stale instructions until **Update** is selected and the page is refreshed.

### `dev rollback <plugin>`
Follow the upgrade steps using the previous release ZIP with **Edit → Upload and replace**, and confirm the rolled-back version. Note any CHANGELOG items that mention data format changes.

### `dev health`
For every plugin in the registry: status, latest release version, open feedback count, last CI result where available. Highlight anything `pending-onboarding`.

## When GitHub tools are unavailable

Produce the complete issue text in a code block, say `Not captured; paste this into <repo>/issues/new`, and stop. Never pretend it was filed.
