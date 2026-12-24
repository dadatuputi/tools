# Zero trust principles

**Bottom line:** Nothing on the network is trusted because of where it sits. Every person, agent and service has its own identity, gets the least access it needs for one task and a short time, from a decision point outside itself, and every grant is logged. Use standard, off-the-shelf parts to do it.

These principles are how [charter principle C3](CHARTER.md) is applied, and the reference for architecture decisions:
- **New builds and refactors** must follow them, and their design or pull request names the principles they meet (`Charter: C3, ZT2, ZT4`).
- **Major bug fixes and incidents** say whether adopting a principle here would have prevented the problem.
- **Departures** are allowed when written down, with a reason and a tracking issue, in the project's list of known exceptions.

Each project says in its own standards how it meets each principle. IDs are stable: add new ones at the end, never renumber.

## Principles

| ID | Principle | Ask yourself | Sources |
|---|---|---|---|
| **ZT1** | **The network grants no trust.** Being on a private network, a VPN or a VLAN is not a reason to allow anything. | If an attacker were already on this network segment, what could they reach without a credential? | NIST SP 800-207 tenets 2 and 6; Ward & Beyer 2014 (BeyondCorp) |
| **ZT2** | **Every subject has its own identity.** People, agents, services and CI runs are separate identities. Agents are non-person identities, not borrowers of a person's login. | Can we tell from the logs exactly which session or service did this? | SP 800-207 tenet 1; SP 800-207A; NCCoE AI agent identity concept paper (2026); South et al. 2025; OWASP Agentic Top 10 ASI03 |
| **ZT3** | **Least privilege, per resource and per session.** Access to one thing gives no access to another. Every system offers a read level and a read-write level. | Is there a narrower grant that still does the job? Is the read-only case served without write rights? | SP 800-207 tenet 3; Saltzer & Schroeder 1975 |
| **ZT4** | **Credentials are short-lived and issued just in time.** No standing secrets on agent hosts, in agent context or in chat. | What happens if this credential leaks today? When does it stop working by itself? | SP 800-207 tenet 3 |
| **ZT5** | **The requester never decides for itself.** A policy decision point outside the requester grants access, and an enforcement point next to the resource applies it. An agent's own judgment or classifier is never the security boundary. | Could the thing asking for access also approve it, or skip the check? | SP 800-207 section 3 (PDP and PEP); Greshake et al. 2023; Debenedetti et al. 2025 (CaMeL) |
| **ZT6** | **Scope by who, what and how long, not by a list of allowed verbs.** | Will the next, slightly different task need a new rule here? If so, scope by resource instead. | SP 800-207 tenet 3 |
| **ZT7** | **Human approval only where the damage can't be undone, and with a phishing-resistant factor at the decision point.** | Is this step irreversible or broad enough to need a person? If not, take the human out of the loop. | NIST SP 800-63-4 (passkeys, AAL2/AAL3) |
| **ZT8** | **Use standard protocols and off-the-shelf parts.** No home-grown authentication, crypto or session handling. | Is there a maintained tool or a documented feature of one we run that already does this? | C2; SP 1800-35 example builds |
| **ZT9** | **Glue holds nothing worth stealing.** Automation and relay components (workflow engines, routers, bots) can notify and pass requests, but do not store high-value secrets or approve anything. | If this glue component were fully compromised, what credentials would the attacker get? | CISA KEV (automation-platform CVEs) |
| **ZT10** | **Authenticate and encrypt every connection, inside the network too.** | Does this connection carry credentials or data in the clear anywhere along the path? | SP 800-207 tenet 2; SP 800-207A |
| **ZT11** | **Log every decision where the requester can't change it, and act on it.** | Would we notice if this access were misused, and who would be told? | SP 800-207 tenets 5 and 7; CISA ZTMM v2 (visibility and analytics) |
| **ZT12** | **Assume breach and limit the blast radius.** | If this component is compromised, how far does it spread, and how fast can we cut it off? | SP 800-207 section 2; DoD ZT Reference Architecture v2.0 |

## Review checklist

Answer these in the design or PR. "Not applicable" is fine when it's true.

1. Which identities does this add or use, and is each one separate (ZT2)?
2. What does each identity get, for how long, and what is the read-only variant (ZT3, ZT4)?
3. Where are the decision point and the enforcement point, and is either inside the requester (ZT5)?
4. Does anything need the owner, and is it truly irreversible (ZT7)?
5. Which off-the-shelf part does the work, and what custom code is left (ZT8, C2)?
6. Does any glue component end up holding a secret (ZT9)?
7. What is logged, where, and what alerts (ZT11)?
8. If it's compromised, what is the blast radius and the kill switch (ZT12)?

## Sources

1. Rose, S., Borchert, O., Mitchell, S., Connelly, S., NIST SP 800-207 *Zero Trust Architecture*, 2020. [doi:10.6028/NIST.SP.800-207](https://doi.org/10.6028/NIST.SP.800-207)
2. Chandramouli, R., Butcher, Z., NIST SP 800-207A *A Zero Trust Architecture Model for Access Control in Cloud-Native Applications*, 2023. [doi:10.6028/NIST.SP.800-207A](https://doi.org/10.6028/NIST.SP.800-207A)
3. NCCoE, NIST SP 1800-35 *Implementing a Zero Trust Architecture*, 2025. [csrc.nist.gov](https://csrc.nist.gov/pubs/sp/1800/35/final)
4. CISA, *Zero Trust Maturity Model* v2.0, 2023. [cisa.gov](https://www.cisa.gov/zero-trust-maturity-model)
5. DoD CIO, *Zero Trust Reference Architecture* v2.0, 2022. [PDF](https://dodcio.defense.gov/Portals/0/Documents/Library/%28U%29ZT_RA_v2.0%28U%29_Sep22.pdf)
6. NIST SP 800-63-4 *Digital Identity Guidelines*, 2025. [pages.nist.gov/800-63-4](https://pages.nist.gov/800-63-4/)
7. Ward, R., Beyer, B., "BeyondCorp: A New Approach to Enterprise Security", *;login:* 39(6), 2014. [research.google](https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/)
8. Saltzer, J. H., Schroeder, M. D., "The Protection of Information in Computer Systems", *Proc. IEEE* 63(9), 1975. [doi:10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939)
9. Buck, C. et al., "Never trust, always verify: A multivocal literature review on current knowledge and research gaps of zero-trust", *Computers & Security* 110, 2021. [doi:10.1016/j.cose.2021.102436](https://doi.org/10.1016/j.cose.2021.102436)
10. NCCoE, *Accelerating the Adoption of Software and AI Agent Identity and Authorization* (concept paper), 2026. [PDF](https://www.nccoe.nist.gov/sites/default/files/2026-02/accelerating-the-adoption-of-software-and-ai-agent-identity-and-authorization-concept-paper.pdf)
11. South, T. et al., *Identity Management for Agentic AI*, OpenID Foundation, 2025. [arXiv:2510.25819](https://arxiv.org/abs/2510.25819)
12. Greshake, K. et al., "Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection", AISec 2023. [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
13. Debenedetti, E. et al., *Defeating Prompt Injections by Design* (CaMeL), 2025. [arXiv:2503.18813](https://arxiv.org/abs/2503.18813)
14. OWASP, *Top 10 for Agentic Applications* (2026), ASI03 Identity and Privilege Abuse. [genai.owasp.org](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
