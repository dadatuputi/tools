# Issue types

What each type needs: the facts to collect from the repo, the questions that
are the user's, the title rule, and the default body. A repo template for the
type replaces the default body ([trackers.md](trackers.md)). Pick the type by
what the issue asks for:

| The user describes | Type |
|---|---|
| Something that worked, or should work, and does not | `bug` (a regression if it worked before) |
| A test that fails, or passes and fails on the same code | `bug`, flaky or failing test |
| A capability, behavior or option that does not exist yet | `feature` |
| Work with no user-visible change: refactor, CI, dependency, cleanup, test gap | `task` |
| A doc that is wrong, missing or unclear | `docs` |
| A choice someone must make before work can go on | `decision` |
| Something that failed in use or in a running service and hurt someone | `incident` |
| A way to break the security of the project or its users | security: not an issue, see the end |
| A question about how to use it | not an issue, see the end |

When the description fits two types, take the one whose fix the user would
check first, and say so in the opening message.

In the bodies below, write "by <who asked>" only when the person who asked
is not the account that files the issue: their tracker username, or their
role ("a nightly CI job"), never an email address or a full name the
tracker does not already show. Otherwise the date stands alone.

## feature

**From the repo.** What exists today that the feature builds on or changes,
with paths and symbols; the settings and the tests nearby; earlier issues and
decisions about the area.

**The user's questions.** Decisions, as a tree: who triggers it and when; what
the user sees; what happens when inputs are missing or wrong; interaction with
existing features; failure and undo; what is out of scope; how a test proves
it.

**Title.** The capability, in the user's terms: "Pause the live transcript
while the microphone is muted". Not the implementation.

**Body.**

```markdown
**<What the feature does and for whom, in one sentence.>**

<Why it is needed, in a sentence or two.> Requested <YYYY-MM-DD>[ by <who asked>].

## Today
What exists now, with paths and symbols.

## Proposal
The behavior, step by step, as the user will see it.

## Decisions
- <decision>: <choice>, because <reason>.

## Defaults taken
- <choice>. Change in a comment before work starts.

## Open questions
- <question> (recommendation: <answer>).

## Out of scope
- <thing>.

## Done when
- [ ] Unit: <input> gives <observable result>.
- [ ] e2e: <action> shows <observable result>.
- [ ] By hand: <what a person does and sees, for paths no suite reaches>.

## Related
- [#N](https://<host>/<owner>/<repo>/issues/N): <why>.
```

## bug

The aim is to let the person who fixes it watch it fail. Symptoms come first;
a diagnosis is an extra, never a substitute.

**From the repo, before asking anything.**

- The commit (`git rev-parse --short HEAD`) and the version from the project's
  manifest; the platform (`sw_vers` or `uname -mprs`); the settings that touch
  the area, read from the config file, with private values replaced.
- The logs the project writes, trimmed to the lines around the failure. Logs
  can hold private content (transcripts, names, paths): quote event names,
  timestamps and error text, never the content.
- Recent commits to the area (`git log --since=<date> -- <paths>`).
- A reproduction, cheapest first: a unit test, a command, a script. Run only
  what the project's rules allow; suites that open an app, a microphone or a
  browser may need the user's permission. Record whether it reproduced, how,
  and how often (3 of 5 tries). If only a running app, real hardware or an
  account this session lacks can reproduce it, say so in the opening
  message, name what would reproduce it, and offer to run it where the
  project's rules allow that with the user's permission.
- Do not check out old commits or bisect in a shared working tree. Name the
  window from tags and the log instead.

**The user's questions.** Only what the repo, the logs and a reproduction could
not settle: the exact steps they took; what they expected; what happened
instead, as exact text (a screenshot supplements the text, never replaces it);
how often; since when, and whether it worked before; what they already tried;
how badly it blocks them and whether a workaround is acceptable meanwhile;
facts about a machine other than this one. Ask about the fix only if two fixes
are plausible and they change behavior differently.

**Title.** The problem and its condition, as the user sees it: "Live transcript
stops updating after a recording is resumed". Not the fix, not the suspected
cause, not "X is broken".

**Body.**

```markdown
**<The symptom and its condition; who it affects and how badly.>**

Reported <YYYY-MM-DD>[ by <who asked>].

## Environment
- Commit or version: <from the repo>
- Platform: <OS and version, runtime, app version>
- Settings that matter: <values, private ones replaced>

## Steps to reproduce
1. <smallest set of steps that still shows the failure>

## Expected
<what should happen>

## Actual
<what happens instead; exact error text or log lines in a code block, trimmed>

## Frequency
<every time | N of M tries | once>, since <version, commit or date | not known>.

## Reproduced
<how this session reproduced it: the command or test and the commit; or that it did not, and what was checked>

## Already tried
- <attempt>: <result>.

## Control case
Works with <version, commit, setting or input>; fails with <the other>.

## Analysis
- Observed: <a fact from the code or a command, with path and symbol>.
- Suspected: <a hypothesis and the evidence for it>.

## Workaround
<what avoids it meanwhile, or none known>

## Done when
- [ ] A test that fails on <commit> and passes after the fix: <input> gives <expected result>.
- [ ] By hand: <action> shows <expected result>.

## Related
- [#N](https://<host>/<owner>/<repo>/issues/N): <why>.
```

The bold first line always carries the impact, since triage sorts on it: who
is affected (everyone, one platform, one setting) and how badly (data lost,
work blocked, a workaround exists, cosmetic). If the user did not say, it is a
question.

Environment, Steps to reproduce, Expected, Actual, Frequency and Reproduced
are always present; an unknown value there reads "Not known" with what was
checked. Already tried, Control case, Analysis and Workaround appear only
with something observed or reported in them; never fill one with "not
verified". Analysis never prescribes the fix. Leave out a suspected cause that
has no evidence behind it; tell the user in chat instead. When the cause is
not known, the Done when test replays the reported steps and checks the
symptom; it does not name a mechanism.

**Regression.** A bug that worked before. Add to Control case the last good and
the first bad version or commit, and link the issue whose fix it undid. Label
it as a regression if the project has such a label.

**Flaky or failing test.** A failing test fails every time since a change; a
flaky test passes and fails on the same code. Body: the test's full name; the
job or workflow and runner; links to the failing runs; the rate (fails N of M
runs); first seen; the failure output, trimmed. Done when: the test passes in
N consecutive runs, with N stated.

## task

Refactors, CI, dependencies, cleanup and test gaps: work a user does not see.

**From the repo.** The code or config the task changes, with paths and
symbols; what depends on it; the tests that cover it.

**The user's questions.** Usually one round: the reason for doing it now, the
scope boundary, and how to tell it is done.

**Title.** An imperative verb and its object: "Move endpoint checks into the
shared core".

**Body.** A paragraph on why, then Today, Change, Out of scope, Done when and
Related, shaped as in `feature`.

## docs

**From the repo.** The page's path or URL, what it says now, and what the code
actually does.

**Title.** The page or topic and what is wrong with it: "Endpoints guide omits
the cloud profile's network warning".

**Body.** Where (path or URL); What is wrong or missing, quoting the current
text; Proposed change, as text or an outline; Done when.

## decision

One question someone must answer before work goes on. The issue makes the
answer easy: real options, a recommendation, and what happens if nobody
answers.

**From the repo.** The code, issues and earlier decisions that bear on it; what
each option would change, with paths.

**The user's questions.** Who decides, if not the user; the date it is needed
by; any option the repo does not show.

**Title.** The question: "Run live transcription on the GPU or the Neural
Engine?"

**Body.**

```markdown
**Decide <the question> by <YYYY-MM-DD>. Recommendation: <option>.**

Raised <YYYY-MM-DD>[ by <who asked>]. Decides: <who>.

## Why now
What is blocked on it, with links.

## Options
### <Option>
- Gain: <what it buys>.
- Cost: <what it costs: time, risk, what it rules out>.

## Recommendation
<option>, because <reason>.

## If nobody decides
On <date>, <default> is taken. Reversible: <yes, and how | no>.

## Related
- [#N](https://<host>/<owner>/<repo>/issues/N): <why>.
```

Mention the person who decides, and only them, when the user names them.

## incident

Something failed in use or in a running service, and someone was hurt by it:
data lost, a meeting not recorded, a service down. The issue records what
happened while it is fresh; the write-up comes before it closes.

**From the repo.** The logs and run links around the failure, trimmed, private
values replaced; the commit or version running; recent changes to the area.

**The user's questions.** What they noticed and when; who else was affected;
what they did about it; whether it is still happening.

**Title.** What failed and when: "Recording lost after the laptop slept,
2026-12-09".

**Body.**

```markdown
**<What failed, for whom, how badly, and whether it is still happening.>**

Reported <YYYY-MM-DD>[ by <who asked>].

## Impact
Who or what was affected, how much, for how long.

## Timeline
- <YYYY-MM-DD HH:MM TZ>: <event> (source: <log line, run, person>).

## Evidence
Log lines, run links and screenshots, trimmed and with private values replaced.

## State
<ongoing | mitigated | resolved>: what was done so far.

## Before closing
- [ ] A blameless write-up: what happened, why the system allowed it, what
      changes. It describes systems and decisions, not people at fault.
```

## Not issues

**Security.** A way to read, change or break things the user should not be
able to, leak secrets or personal data, or run code. Do not file it publicly
and do not put the details in chat-visible tracker text. Find the project's
route: `SECURITY.md` (at the root, `.github/` or `docs/`), the contact links in
the template config, the project's instructions, private vulnerability
reporting on GitHub, or a confidential issue on GitLab
(`glab issue create --confidential`) when the policy names one. Draft the report in a scratch file outside the repo (summary, details,
proof of concept, impact) and tell the user the route. If there is no route,
the only public issue allowed asks the maintainers for a security contact and
contains no details.

**Question.** Answer it from the code and docs. If the project routes questions
elsewhere (discussions, a forum, contact links), say so. If the answer shows a
gap in the docs, offer a `docs` issue instead.
