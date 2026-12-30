# Standards for every project

Explicit rules that every project follows. Principles are in [the charter](charter/CHARTER.md); a project's own rules
stay in that project and may add detail or be stricter. A project's `AGENTS.md` links this page directly, so every rule
here is one link away from it. Each section names the charter principles it serves.

## Names

Commit subjects and pull request titles follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):
`type(scope): description`, at most 72 characters. The scope is optional. Mark a breaking change with `!` and a
`BREAKING CHANGE:` footer. Issue titles are plain sentences with no prefix. Nothing older is renamed.

Types: `feat` (new behaviour), `fix` (bug), `perf` (faster), `refactor` (same behaviour, new shape), `docs`, `test`,
`ci`, `build` (packaging and dependencies), `chore` (upkeep), `style` (formatting), `revert`.

Serves C2, C6, C10.

## Versions

A project that releases versions uses one of these two schemes, and no other. The "Use it for"
column applies when a project first picks one: a project already releasing with either keeps it.

| Scheme | Use it for | Form |
|---|---|---|
| [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) | Libraries, and the charter | `MAJOR.MINOR.PATCH` |
| [Calendar Versioning](https://calver.org/) | Apps, container images and add-ons | `YYYY.M.D`, for example `2026.12.29`; a second release the same day is `2026.12.29.1` |

- Calendar versions have no leading zeros. The four-number form is not a valid semantic version, so check that the
  tools reading it accept it.
- A calendar version says when, not what broke: every release has a changelog that names breaking changes.

Serves C2, C10.

## Skills

Skills follow the open [Agent Skills specification](https://agentskills.io/specification), and a skill is just as useful
with every provider.

- One shared copy of each skill, in neutral wording. Anything a provider needs to load it is thin packaging beside the
  skill.
- A skill may use a capability only one provider has, such as a question prompt or helper agents, if it also says what
  to do without it.
- A provider-specific extension to the format (a field or file only one provider reads) is allowed only when the skill
  cannot be improved within the specification. The pull request justifies it in full, and the owner accepts it before
  it merges.
- `agentskills validate` passes for every skill.

Serves C2, C10.
