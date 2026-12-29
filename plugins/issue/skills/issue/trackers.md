# Trackers: the fallback

Use this only when the project's own instructions do not say how its issues
are filed. When they do, they win.

## Which tracker

Read `git remote get-url origin`.

| Remote host | Tracker |
|---|---|
| `github.com` or a GitHub Enterprise host | GitHub |
| `gitlab.com` | GitLab |
| Any other host | Ask it: `curl -s https://<host>/api/v1/version` answers with a version on Forgejo and Gitea; `https://<host>/api/v4/version` exists on GitLab (401 without a token). If neither answers, ask the user. |
| No remote | Ask the user where the project tracks work. |

Issues may live elsewhere even when the code is on a git host (Jira, Linear, a
folder of markdown files). The project's instructions say so; this table cannot.
On GitHub, `gh repo view --json hasIssuesEnabled` tells you whether issues are
on at all.

## Commands

| Tracker | List labels | Search issues | Read one | File | Comment |
|---|---|---|---|---|---|
| GitHub | `gh label list` | `gh issue list --state all --search "<words>"` | `gh issue view N --comments` | `gh issue create --title T --body-file F --label a,b` | `gh issue comment N --body-file F` |
| GitLab | `glab label list` | `glab issue list --all --search "<words>"` | `glab issue view N --comments` | `glab issue create --title T --description-file F --label a,b` | `glab issue note N < F` |
| Forgejo or Gitea | `labels` | `search "<words>"` | `view N` | `create --title T --body-file F --labels a,b` | `comment N --body-file F` |

Forgejo and Gitea go through
`python3 <skill dir>/scripts/gitea_api_issue.py --token-service <svc> <subcommand>`,
where `<skill dir>` is the base directory shown when this skill loads.
`<svc>` is the macOS Keychain service the project documents for its token
(project instructions or project memory); the script also reads
`$FORGEJO_TOKEN`. If neither is documented, ask the user. Never search the
Keychain. `create` and `comment` take `--dry-run`, which checks the labels
exist and prints what would be sent. If the project documents `tea` or `fj`
instead, use that. The helper exists because no official CLI covers Forgejo
(checked 2026-12: `tea` is archived, its successor `gt` targets Gitea, and
`fj` documents no dry run, no labels on create and no token from the
environment). It takes the token from the Keychain or the environment, adds the
dry run and refuses unknown labels.

For any other tracker, use the project's documented tool or a connected
integration. With neither, end with paste-ready text.

## Links and attachments

A file link pins the full commit hash (`git rev-parse HEAD`), so it still
points at the code the issue describes after the file changes:

| Tracker | File at a commit |
|---|---|
| GitHub | `https://<host>/<owner>/<repo>/blob/<sha>/<path>#L<n>` |
| GitLab | `https://<host>/<owner>/<repo>/-/blob/<sha>/<path>#L<n>` |
| Forgejo or Gitea | `https://<host>/<owner>/<repo>/src/commit/<sha>/<path>#L<n>` |

Pin only a commit the remote has (`git branch -r --contains <sha>` prints a
branch). For a commit that is only local, link the file on the default branch
and name the commit in the text.

None of the commands above attaches a file to an issue. Unless the project
documents a way, list each screenshot's path in the approval message for the
user to drag onto the issue page after filing.

## Templates

List them before drafting:

```bash
find . -maxdepth 3 -ipath '*issue_template*' -not -path './node_modules/*'
find . -maxdepth 3 -ipath '*.gitlab/issue_templates*'
```

| Host | Where it looks |
|---|---|
| GitHub | `.github/ISSUE_TEMPLATE/*.md` and `*.yml` (issue forms), with `config.yml` beside them |
| GitLab | `.gitlab/issue_templates/*.md` |
| Forgejo | `.forgejo/`, `.gitea/`, `.github/` and `docs/`, each with an `ISSUE_TEMPLATE/` or `issue_template/` folder of `.md`, `.yaml` or `.yml` files, and `config.yml` or `config.yaml` beside them |
| Gitea | `.gitea/` and `.github/`, as a folder or a single `ISSUE_TEMPLATE.md` / `.yaml` |

The host uses the templates on the default branch. If the local branch
differs, read them with `git show origin/<default>:<path>`.

**Template config.** `blank_issues_enabled: false` means the project wants every
issue to use a template. `contact_links` routes some kinds away from the
tracker (questions, security); follow them.

**Markdown templates.** The frontmatter gives `name`, `about`, a `title` prefix
and `labels`; apply the prefix and the labels yourself, since filing from the
command line does not. Keep the template's headings and order; drop its
instructional comments.

**Issue forms (YAML).** Render the body the way the web form would: each field
as `### <label>` followed by the answer, and `_No response_` for an optional
field left empty. A required field is never empty; write "Not known" and what
was checked. A dropdown answer is one of its options, verbatim. Tick a checkbox
only when it is true: one about something this session did ("I searched
existing issues") only if it did; one that states the user's consent or
agreement only if the user said so.

**Projects you do not own.** Read the contributing guide before drafting. Some
projects bar AI-written text in issues or ask that it be marked; tell the user
before drafting a body they would post as their own.
