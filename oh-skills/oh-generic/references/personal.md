# Developer Identity

<!-- KEYWORDS: developer identity, GitHub handle, fork repo, gh api user, personal identifiers, sign-off, git config user.name, git config user.email, markus7017 -->

Personal identifiers for the developer using this skill, shared across all binding-specific
skills. Replace with your own values to adapt the skill.

---

| Field | Value |
|---|---|
| Name | Markus Michels |
| GitHub handle | `markus7017` |
| Email (personal) | `markus7017@gmail.com` |
| Email (work) | `markus.michels@mgm-tp.com` |
| Fork repo | `markus7017/openhab-addons` |

Working directory is per-binding — see the binding-specific skill's own `personal.md`.

## Usage

- GitHub issue creation: `gh issue create --assignee $(gh api user -q .login)`
- GitHub PR creation: `gh pr create --head $(gh api user -q .login):<branch> --assignee $(gh api user -q .login)`
- Git push target: `git push fork <branch>` (remote `fork` points to `$(gh api user -q .login)/openhab-addons`)
- Sign-off identity: read from `git config user.name` and `git config user.email` — do not hardcode

> **Note:** all `markus7017` / `Markus Michels` / `markus7017@gmail.com` values above are this developer's actual values.
> To adapt this skill for another user, replace them — or, better, derive them at runtime from `gh api user` and `git config`.
