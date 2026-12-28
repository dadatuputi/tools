# What the charter's sources say

**Bottom line:** One entry for each source cited in [CHARTER.md](CHARTER.md) and [ZERO-TRUST.md](ZERO-TRUST.md): what it says, what to do with it, and how much of it was read. It is here so that you can act without searching for the source. Open the original when the entry says it was not read in full and your decision turns on it.

The entries are summaries and short quotes, written on 2026-12-28. They are not the sources, and they add no rules: where an entry and the charter differ, the charter wins. **Read** says how far each summary can be trusted.

## Design and simplicity

### Brooks 1987, "No Silver Bullet"
[doi:10.1109/MC.1987.1663532](https://doi.org/10.1109/MC.1987.1663532) · Used by C1, C2 · **Read:** the technical report version ([UNC TR86-020](https://www.cs.unc.edu/techreports/86-020.pdf)).
- **Says:** software work splits into essential tasks (the problem itself) and accidental ones (how we express it). No single technique gives a tenfold gain. Among the ways to attack the essential part: "exploiting the mass market to avoid constructing what can be bought", rapid prototyping, growing a system in increments, and great designers.
- **Do:** before building, look for something to buy or reuse. If you build, grow a small working version instead of designing all of it up front.

### Moseley and Marks 2006, "Out of the Tar Pit"
[Copy of the paper](https://curtclifton.net/papers/MoseleyMarks06a.pdf) (no DOI) · Used by C1 · **Read:** the paper's argument on causes of complexity.
- **Says:** "Complexity is the root cause of the vast majority of problems with software today." State is the biggest cause, then control flow, then sheer code volume.
- **Do:** to simplify, first remove stored state that can be derived or does not need to exist, then branching and ordering, then code.

## Attention, review and recovery

### Parasuraman, Sheridan and Wickens 2000, levels of automation
[doi:10.1109/3468.844354](https://doi.org/10.1109/3468.844354) · Used by C5 · **Read:** the abstract only ([PubMed](https://pubmed.ncbi.nlm.nih.gov/11760769/)).
- **Says:** automation applies to four kinds of work (gathering information, analysing it, deciding, acting), each at any level from manual to fully automatic. The first test of a level is its effect on the human; secondary tests include how reliable the automation is and what a wrong decision or action costs.
- **Do:** set the level separately for each of the four. Let agents gather and analyse freely; choose how far they decide and act by how reliable they are and what a mistake would cost. The line "ask only where undo is impossible" is this charter's choice, not the paper's.

### Beyer et al. 2016, *Site Reliability Engineering*, ch. 15
[sre.google](https://sre.google/sre-book/postmortem-culture/) · Used by C8 · **Read:** the first part of the chapter.
- **Says:** a postmortem is a written record of an incident, its impact, the actions taken, the root causes and the follow-ups that stop it recurring. It is blameless. Triggers are agreed beforehand, such as user-visible downtime, data loss, a person having to step in, slow resolution or monitoring that failed. It gets reviewed, including whether the root cause went deep enough and the action plan fits.
- **Do:** when a trigger applies, write impact, actions, root cause and prevention, describe what the system let happen rather than who erred, and have someone else review it.

### Beyer et al. 2018, *The Site Reliability Workbook*, ch. 16
[sre.google](https://sre.google/workbook/canarying-releases/) · Used by C11 · **Read:** the chapter's definitions and guidance on canaries.
- **Says:** a canary is "a partial and time-limited deployment of a change in a service and its evaluation". It needs a subset to deploy to, a way to judge good or bad, and a place in the release process. Run one canary at a time, make it big and long enough to be representative, and judge it on a few ranked metrics (about a dozen at most).
- **Do:** deploy to one host or site first, decide beforehand which measures mean failure, wait long enough to see them, and only then continue.

## Branches, versions and cleanup

### DORA, trunk-based development
[dora.dev](https://dora.dev/capabilities/trunk-based-development/) · Used by Hygiene · **Read:** the capability page.
- **Says:** teams do better with three or fewer active branches, merging to the trunk at least daily, and no code freezes or separate integration phases.
- **Do:** keep branches small and merge them the day you can. The 30-day limit in Hygiene is this charter's backstop, not DORA's number.

### Git, `git-worktree` manual
[git-scm.com](https://git-scm.com/docs/git-worktree) · Used by Hygiene · **Read:** the commands used here.
- **Says:** "Only clean worktrees (no untracked files and no modification in tracked files) can be removed. Unclean worktrees or ones with submodules can be removed with `--force`." `git worktree prune` clears the records of worktrees whose folders were deleted by hand. `git worktree lock` stops pruning, for a folder on a drive that is not always mounted.
- **Do:** remove with `git worktree remove`. If it refuses, look at the changed and untracked files first and save what matters; use `--force` only after that.

### Preston-Werner, Semantic Versioning 2.0.0
[semver.org](https://semver.org/spec/v2.0.0.html) · Used by "Changing the charter" · **Read:** the specification.
- **Says:** MAJOR is for incompatible changes, MINOR for compatible additions, PATCH for fixes. A released version's contents must not be modified.
- **Do:** never move or rewrite a release tag; release a new number.

### NIST SP 800-53 Rev. 5, SI-12 and SI-14
[doi:10.6028/NIST.SP.800-53r5](https://doi.org/10.6028/NIST.SP.800-53r5) · Used by Hygiene · **Read:** the two controls.
- **Says:** SI-12: "Manage and retain information within the system and information output from the system in accordance with applicable laws ... and operational requirements", over its whole life. SI-14: run components that start in a known state and are ended after use or on a schedule.
- **Do:** give everything you write a stated lifetime. Prefer a fresh, throwaway environment to one that collects files.

### systemd, `tmpfiles.d` manual
[freedesktop.org](https://www.freedesktop.org/software/systemd/man/latest/tmpfiles.d.html) · Used by Hygiene · **Read:** the line types and age rules.
- **Says:** an `e` line cleans the contents of an existing directory by age. A file is kept if any of its modification, access or change times is newer than the limit (directories ignore change time). The age field's "age-by" prefix narrows which times count. Holding a file lock (`flock`) on a file or directory makes cleanup skip it.
- **Do:** for a scratch directory write `e /path - - - 30d`. When testing, remember that a freshly copied or changed file has a new change time and will be kept; `m:30d` judges by modification time alone.

## Zero trust

### NIST SP 800-207, *Zero Trust Architecture*
[doi:10.6028/NIST.SP.800-207](https://doi.org/10.6028/NIST.SP.800-207) · Used by C3, ZT1 to ZT6, ZT10 to ZT12 · **Read:** section 2 (tenets and network assumptions) and the start of section 3.
- **Says (tenets):** (1) every data source and service is a resource; (2) all communication is secured, and network location implies no trust; (3) access is granted per session with the least privilege for the task, and access to one resource grants none to another; (4) policy is dynamic, using identity, application and device state and other signals; (5) the posture of every asset is monitored and none is inherently trusted; (6) authentication and authorization are strictly enforced before access, and re-evaluated as it goes on; (7) collect information about assets and requests and use it to improve.
- **Says (network and parts):** behave as if an attacker is already on the private network. A policy engine makes and logs each decision, a policy administrator carries it out, and an enforcement point in front of the resource opens, watches and ends the connection.
- **Do:** for anything that grants access, name the resource, the identity asking, what they get and for how long, where the decision is made, where it is enforced and where it is logged. "No standing secrets" (ZT4) and "not a list of verbs" (ZT6) are this charter's choices built on tenet 3.

### NIST SP 800-207A, cloud-native access control
[doi:10.6028/NIST.SP.800-207A](https://doi.org/10.6028/NIST.SP.800-207A) · Used by ZT2, ZT10 · **Read:** the abstract only.
- **Says:** move from controls based on network position (addresses, subnets) to controls based on identity, including an identity for each application and service, enforced by gateways, sidecar proxies and workload identity (such as SPIFFE), wherever the service runs.
- **Do:** write access rules that name a service identity, not an address.

### NIST SP 1800-35, implementing zero trust
[csrc.nist.gov](https://csrc.nist.gov/pubs/sp/1800/35/final) · Used by ZT8 · **Read:** the abstract only.
- **Says:** NIST and 24 collaborators built 19 example zero trust setups from commercial technology.
- **Do:** look for an existing build or product before designing your own.

### CISA, *Zero Trust Maturity Model* 2.0
[cisa.gov](https://www.cisa.gov/zero-trust-maturity-model) · Used by ZT11 · **Read:** the landing page and the structure of the model.
- **Says:** five pillars (identity, devices, networks, applications and workloads, data) with shared capabilities including visibility and analytics, each rated traditional, initial, advanced or optimal.
- **Do:** for each pillar, check that you can see what happened there. Use the stages to pick a next step, not to do everything at once.

### DoD *Zero Trust Reference Architecture* 2.0
[dodcio.defense.gov](https://dodcio.defense.gov/library/) · Used by ZT12 · **Read:** not read; the publisher's site refused the fetch.
- **Do:** rely on SP 800-207 for ZT12, and read this one before citing it for anything else.

### NIST SP 800-63-4, digital identity
[pages.nist.gov/800-63-4](https://pages.nist.gov/800-63-4/) · Used by ZT7 · **Read:** the authenticator assurance levels (volume B).
- **Says:** at level AAL2 a verifier must offer a phishing-resistant option. AAL3 requires a phishing-resistant authenticator with a key that cannot be exported, so synced passkeys do not qualify. Passwords, printed codes and codes sent out of band are not phishing-resistant.
- **Do:** make approvals with a passkey or security key. Use a device-bound key where the step is the most damaging.

### Ward and Beyer 2014, BeyondCorp
[research.google](https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/) · Used by ZT1 · **Read:** the first three pages of the article.
- **Says:** once a perimeter is breached the attacker reaches the intranet easily, so treat the internal network as no safer than the internet. Access depends on device and user credentials, wherever the request comes from. It uses a device inventory, a certificate per device, single sign-on with short-lived tokens, and a proxy in front of applications that checks access and enforces encryption.
- **Do:** put each service behind a check of who is asking, from inside as much as from outside.

### Saltzer and Schroeder 1975, protection of information
[doi:10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939) · Used by C6, ZT3 · **Read:** the design principles ([author's copy](https://web.mit.edu/Saltzer/www/publications/protection/Basic.html)).
- **Says (eight principles):** economy of mechanism ("Keep the design as simple and small as possible"); fail-safe defaults ("Base access decisions on permission rather than exclusion"); complete mediation ("Every access to every object must be checked for authority"); open design; separation of privilege; least privilege; least common mechanism; psychological acceptability.
- **Do:** deny unless allowed, check on every path, grant only what the job needs, and make the safe way the easy way.

### Buck et al. 2021, zero trust literature review
[doi:10.1016/j.cose.2021.102436](https://doi.org/10.1016/j.cose.2021.102436) · Listed in ZERO-TRUST.md · **Read:** the title and the opening of the abstract only.
- **Says:** a review of academic and practitioner writing on zero trust and the gaps in research.
- **Do:** use it to find further reading. Don't cite it for a specific claim without reading it.

## Agents

### NCCoE 2026, agent identity and authorization (concept paper)
[csrc.nist.gov](https://csrc.nist.gov/pubs/other/2026/02/05/accelerating-the-adoption-of-software-and-ai-agent/ipd) · Used by ZT2 · **Read:** the abstract and the passages on identity and authorization. A draft, not a standard.
- **Says:** asks how existing identity standards apply to AI agents: identification, authentication, authorization, auditing and non-repudiation, and controls against prompt injection.
- **Do:** give each agent its own identity and tie its actions to it in logs.

### South et al. 2025, identity management for agentic AI
[arXiv:2510.25819](https://arxiv.org/abs/2510.25819) · Used by ZT2 · **Read:** the abstract and the passages on delegation, tokens and removal.
- **Says:** "User impersonation by agents should be replaced by delegated authority": an agent proves what it was delegated and stays distinguishable from the person. Use short-lived, rotated credentials over static API keys, decide access in a central identity or authorization service, and remove a retired agent's identity and grants everywhere. Many approval prompts lead to reflexive approval.
- **Do:** never give an agent a person's login. Grant by policy so that people are asked rarely.

### Greshake et al. 2023, indirect prompt injection
[arXiv:2302.12173](https://arxiv.org/abs/2302.12173) · Used by ZT5 · **Read:** the abstract only.
- **Says:** text an application retrieves (pages, mail, files) can carry instructions that the model follows, so the line between data and instructions is blurred, and effective defences were lacking.
- **Do:** treat whatever an agent reads as untrusted, and don't rely on the agent to refuse it.

### Debenedetti et al. 2025, CaMeL
[arXiv:2503.18813](https://arxiv.org/abs/2503.18813) · Used by ZT5 · **Read:** the abstract only.
- **Says:** take the control flow and data flow from the trusted request, so untrusted data cannot change what the program does, and enforce permissions when tools are called. It reports 77% of tasks done with provable security, against 84% with no defence.
- **Do:** enforce limits where the tool is called, outside the model.

### OWASP Agentic Top 10 (2026), ASI03 identity and privilege abuse
[genai.owasp.org](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) · Used by ZT2 · **Read:** only the publisher's short description as a search result showed it; the page refused the fetch.
- **Says:** this risk "exploits dynamic trust and delegation in agents to escalate access and bypass controls by manipulating delegation chains, role inheritance, control flows, and agent context", which includes cached credentials.
- **Do:** don't let one agent's access, approval or cached credential pass to another just because it asked.

## Automation that holds secrets

### CISA Known Exploited Vulnerabilities, automation platforms
[cisa.gov catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · Used by ZT9 · **Read:** a [news report](https://securityaffairs.com/189326/security/u-s-cisa-adds-a-flaw-in-n8n-to-its-known-exploited-vulnerabilities-catalog.html) of one entry, not the catalog.
- **Says:** in March 2026 CISA listed CVE-2025-68613 in the n8n workflow platform as exploited: a signed-in user could run code with the platform's own privileges.
- **Do:** assume an automation tool can be taken over, and keep nothing in it that would matter if it were.
