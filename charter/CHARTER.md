# Agent charter

**Version 1.3.0** ([changelog](https://github.com/dadatuputi/tools/blob/main/charter/CHANGELOG.md)) <!-- x-release-please-version -->

**Bottom line:** Build the simplest thing that works, out of off-the-shelf parts, on zero trust. Spend the owner's attention only where a step can't be undone. Every design, refactor and major bug fix names the principles below that it follows, and says why when it departs from one.

The owner is the person the work is for. The charter applies to every agent and person doing that work, whatever the vendor or model. **Read it first**, then the project's own rules, which may add detail or be stricter.

This folder holds principles only: no names, host names, addresses, accounts or grants. Those belong in each project.

## Start here

Being pointed at this charter is enough: follow it from then on. It asks three things of you.

1. **Apply it to all future work.** Read the principles before you design, build, change or recommend anything, and check the result against them before you call it done (C7).
2. **Apply it to past work: review it, don't rewrite it.** Go through what the project already has (code, scripts, pipelines, services, access) and list in one issue what departs from a principle. For each item say replace, delete or keep, and why. Fix during the review only what is small and easy to undo. Anything larger is its own change, made when the owner picks it from the list or when that part next breaks or is extended (C2). Until then it stays as it is.
3. **Check for updates, then do 1 and 2 again.** Check at the start of every task. An agent that lives for one task checks once. One that keeps running checks each time it picks up new work. No timer is needed: a project nobody is working on has nothing to apply.

To check, compare the version above with the one in the project's `AGENTS.md` (or equivalent), whose first line points here and records the last version its past work was reviewed against:

`Read the charter first: https://github.com/dadatuputi/tools/blob/main/charter/CHARTER.md (past work reviewed: v1.3.0)` <!-- x-release-please-version -->

| The project's line shows | Past work |
|---|---|
| The current version, or one that differs only in the last number | Nothing to do. |
| An older first or second number | Read the changelog entries since then and review past work against what they changed, not the whole charter. |
| No version | It was never reviewed: review it against the whole charter. |

The change that files the review also updates the line. If a review is due and isn't your task, don't stop for it: open one issue that asks for it, unless one is open, and carry on. If your environment gave you a fixed copy of this charter and the changelog shows a newer version, follow your copy and report it the same way.

## Principles

| ID | Principle | What it means in practice | Source |
|---|---|---|---|
| **C1** | **Reduce complexity.** | Each change should leave fewer moving parts, or say what it retires in exchange for what it adds. Prefer deleting a component to adding one that works around it. Don't build for needs nobody has asked for. | Brooks 1987; Moseley & Marks 2006 |
| **C2** | **Off-the-shelf first, built for what comes next.** | Start from how this is normally done (best practice), and plan for what is still to come: prefer what keeps working with little upkeep over what fits only today's case. Use a documented feature of software already running, then a maintained open-source tool. A tool with no or few users, whose upkeep rests on someone else, has to earn its keep: use it, or fork it as a base, only after you have reviewed its code and tested it yourself. If neither fits, change the requirement before writing code. Custom code is the last resort: a design, change or recommendation that adds or keeps it names what was checked and why it did not fit. Existing code gets the same question when it breaks or is extended. Keep custom code small and off the hosts: hosts run native tools, not custom apps. Fork only with a plan to upstream or drop the fork. | Brooks 1987 |
| **C3** | **Zero trust by default.** | Follow [ZERO-TRUST.md](ZERO-TRUST.md) (ZT1 to ZT12) for anything new and every refactor. A major bug fix states whether adopting one of its principles would have prevented it. | NIST SP 800-207 |
| **C4** | **Documented before built.** | A plan rests on documented features or working examples for the exact versions in use, is worked out to the level of real config, and is shown to stand up (a test rig or dry run) before the build starts. | |
| **C5** | **Spend attention only where undo is impossible.** | Reversible, in-scope work goes ahead on the recommended default and is reported afterwards. Only steps that can't be undone wait for the owner, for example deleting data for good, spending money, or publishing or messaging outside the project. Where the system has its own approval step, that step is the approval: don't also ask in chat. Ask once, keep working on everything else, and never route agent-to-agent coordination through the owner. | Parasuraman et al. 2000 (cost of consequences is one test of how far to automate) |
| **C6** | **Enforce in the system, not in prose.** | A rule that must hold every time belongs in a gate check, branch protection, a policy at the decision point or a credential's scope. Text in an instruction file is guidance; a control is what stops the mistake. What the access system accepts for your role is authorized; what it refuses is not, whatever a file says. | Saltzer & Schroeder 1975 |
| **C7** | **Done means verified, by something the author can't edit.** | Feature-sized changes, tested end to end before they are opened. Required checks, dry runs and end-to-end tests decide the merge. The author ships it through the project's pipeline and confirms it is live, and never hands the owner a deploy or a log to read. | |
| **C8** | **Root cause first, then prevention.** | Fix the cause with existing tooling, not the symptom. Closing a bug or incident records what will stop it coming back (an alert, a check, a principle adopted). | Beyer et al. 2016 |
| **C9** | **State lives in git and docs.** | Decisions, designs, rules and runbooks go in a repository (personal notes go in the owner's notes), not in a chat or a model's memory. A rule set in chat goes into the project's rules by change request the same day. One writer per area; parallel work goes through branches and a merge queue. | |
| **C10** | **Vendor-neutral, one source.** | Any agent, model or cloud provider can be dropped in or swapped out, in any role (builder, reviewer, coordinator), without redesign. Build on open protocols and tools that run anywhere; between agents, the goal is A2A. Don't give up a capability to stay neutral: where full use of a provider's service needs a custom adapter, write one. The adapter is thin and only translates, and nothing else depends on that provider, so the next one gets its own adapter in the same place. C2 applies to it: say what was checked and why it did not fit. Principles, rules, tooling and commit trailers work for any agent. Each kind of text has one home (principles here, explicit rules in the project's standards, steps in procedures), and every other file links instead of copying. Vendor-specific files (for example `CLAUDE.md`) hold only what that vendor needs and point back. | |
| **C11** | **Review the whole system before risky changes.** | A change that is destructive or one-way, touches shared state (DNS, routing, authentication, secrets) or deploys on its own gets a written review of the whole system, rolls out in stages with a check between, and proves the service works afterwards. Cheap targeted tests before more end-to-end tests. | Beyer et al. 2018 (staged rollout) |
| **C12** | **Reach systems only through the access path you were given.** | Use the project's sanctioned route, never the owner's browser or computer, or a service exposed for the occasion. A missing route is the defect: file it and close it with a route, not a detour. Fixes are general (every host, every agent), not built for one task. | |

## Hygiene

Whoever makes it removes it. Work isn't done (C7) while what it left behind is still there, and a cleanup that depends on someone remembering it will not happen (C6): prefer the setting or timer that removes it.

| What | Rule | Removed by |
|---|---|---|
| **Branches** | Short-lived, one change each. A branch with no open change request and no commit for 30 days is listed for the owner with its tip commit, then removed. | The forge's "delete branch after merge" setting. |
| **Worktrees and extra checkouts** | Made in one known place per machine, and removed when the branch merges or the task ends. | `git worktree remove`, then `git worktree prune`. |
| **Backups an agent makes** | Version control is the backup for tracked files: no copies beside the original. A copy that is really needed goes in the scratch area with an expiry. | The scratch area's expiry. Real backups follow their own retention rules. |
| **Artifacts, caches and temporary files** | Written only in the designated scratch or artifact area, never beside source or in a home directory. | A system timer or the CI service's artifact retention. |
| **Repositories** | Every repository that holds work has a remote. | n/a |

**Switching it on:** each project's standards name the exact setting or timer for every row on each forge and machine it uses, and who owns it. A row with no setting is a gap to file.

An agent always deletes its own work when it is done with it (branches, change requests, worktrees, files), without asking. No project rule takes that away. Anything that you can't show you or your team made is recorded and put to its owner (C5). Judge "merged" by the change request or the content, not by ancestry: a squash or rebase merge leaves a merged branch looking unmerged.

## How to use it

- **In a project:** start its `AGENTS.md` (or equivalent) with the line shown in "Start here". Project rules cite principle IDs and don't copy their text.
- **Designs and refactors:** a short "Charter" section lists the principles that shaped the design, the zero trust principles it meets, and any departure with its reason and a tracking issue.
- **Pull requests:** the body carries one line with the version you followed and the principles that mattered, for example `Charter: v1.3.0, C1, C2, ZT4 (replaces a stored token with short-lived credentials)`. When none did, write `n/a (typo)` in place of the principles. <!-- x-release-please-version -->
- **Standards:** every explicit rule names the principle it serves (`C5`, `ZT7`). A rule that serves none is a candidate for deletion.
- **Major bug fixes and incidents:** the closing comment says which principle, if any, would have prevented it, and whether it is being adopted now.
- **Departures:** allowed when written down. A departure without a reason is a review finding.

## Changing the charter

Propose changes by pull request. A change to a principle's meaning needs the owner's word; wording fixes and new sources don't. IDs are stable: add new ones at the end, never renumber, and mark a dropped one "Retired". Cite a source by its publisher's page (a DOI or a landing page), not a PDF file, unless the PDF is all there is.

The charter, [ZERO-TRUST.md](ZERO-TRUST.md) included, has one version number, which follows [Semantic Versioning](https://semver.org/):

| Number | Goes up when | Commit and pull request title |
|---|---|---|
| First | A principle is dropped or now asks for something different. | `feat(charter)!: ...` with a `BREAKING CHANGE:` footer |
| Second | A principle or rule is added. | `feat(charter): ...` |
| Third | Only wording or sources change. | `fix(charter): ...` |

The title is all you write: don't edit a version number or the [changelog](CHANGELOG.md) by hand. After the change merges, [release-please](https://github.com/googleapis/release-please) opens a release pull request that sets both. Check that its number fits the table, then merge it. That creates the tag (`charter-v` and the number), so any version can be read back later. Then move every environment that loads a fixed copy to the tagged commit. A `docs(charter)` title makes no new version, so don't use it for a change to this text.

## Sources

[SOURCES.md](SOURCES.md) says what each source says and what to do with it, so you rarely need to search for one. Read an entry when its "use it when" applies; none is required reading before ordinary work.

- Beyer, B., Jones, C., Petoff, J., Murphy, N. R. (eds.), *Site Reliability Engineering*, 2016, ch. 15 "Postmortem Culture". [sre.google](https://sre.google/sre-book/postmortem-culture/) **Use it when:** closing an incident or bug (C8): follow its postmortem format.
- Beyer, B. et al. (eds.), *The Site Reliability Workbook*, 2018, ch. 16 "Canarying Releases". [sre.google](https://sre.google/workbook/canarying-releases/) **Use it when:** planning a risky change (C11): stage it the way the chapter describes.
- Brooks, F. P., "No Silver Bullet: Essence and Accidents of Software Engineering", *IEEE Computer* 20(4), 1987. [doi:10.1109/MC.1987.1663532](https://doi.org/10.1109/MC.1987.1663532) **Use it when:** weighing a build against off-the-shelf (C1, C2).
- Moseley, B. and Marks, P., "Out of the Tar Pit", 2006. No DOI or publisher page: [copy of the paper](https://curtclifton.net/papers/MoseleyMarks06a.pdf). **Use it when:** a design has grown hard to follow (C1): look for state and control you can remove.
- Parasuraman, R., Sheridan, T. B., Wickens, C. D., "A model for types and levels of human interaction with automation", *IEEE Transactions on Systems, Man, and Cybernetics, Part A* 30(3), 2000. [doi:10.1109/3468.844354](https://doi.org/10.1109/3468.844354) **Use it when:** deciding whether a step needs the owner (C5).
- Preston-Werner, T., *Semantic Versioning 2.0.0*. [semver.org](https://semver.org/spec/v2.0.0.html) **Use it when:** numbering a change to the charter.
- Rose, S. et al., NIST SP 800-207 *Zero Trust Architecture*, 2020. [doi:10.6028/NIST.SP.800-207](https://doi.org/10.6028/NIST.SP.800-207) **Use it when:** designing anything that grants access (C3): check it against the tenets.
- Saltzer, J. H., Schroeder, M. D., "The Protection of Information in Computer Systems", *Proc. IEEE* 63(9), 1975. [doi:10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939) **Use it when:** writing or reviewing a control (C6): check least privilege and fail-safe defaults.
- DORA, "Trunk-based development" (three or fewer active branches, merged at least daily). [dora.dev](https://dora.dev/capabilities/trunk-based-development/) **Use it when:** setting or questioning a branch rule (Hygiene).
- Git, `git-worktree` manual. [git-scm.com](https://git-scm.com/docs/git-worktree) **Use it when:** removing a worktree, or one will not remove (Hygiene).
- NIST SP 800-53 Rev. 5, 2020, SI-12 "Information Management and Retention" and SI-14 "Non-persistence". [doi:10.6028/NIST.SP.800-53r5](https://doi.org/10.6028/NIST.SP.800-53r5) **Use it when:** deciding how long to keep something, or whether to keep it at all (Hygiene).
- systemd, `tmpfiles.d` manual (age-based cleanup). [freedesktop.org](https://www.freedesktop.org/software/systemd/man/latest/tmpfiles.d.html) **Use it when:** writing an expiry for scratch files on a Linux host (Hygiene).
