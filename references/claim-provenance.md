# Claim provenance

Use this file to preserve the distinction between a supplied critique and the auditor's testable interpretation. A source claim is not itself a Pass/Fail rule.

This repository contains only partial source conversations and the posts supplied in chat. It does not contain a complete archive or index of the hundreds of posts described by the author, so this mapping makes no claim of full corpus coverage. Add an identifiable source and its scope before using another critique to change a scored row.

| Source | Claim available in this repository | Derived check | Limit |
|--------|------------------------------------|---------------|-------|
| User-supplied post, Oliver `@Oliver_Clingain`, 2026-09-26 | “The rollback question is the good one, vibe coded apps rarely have a plan for it.” | `rollback-trap`, `rollback-unproven`, `migration-rollback-break`, and `restore-unproven`: can a failed release revert code/config and recover or reconcile durable data, with a safe rehearsal? | The post supplies no product type, deployment design, or incident example. The “Yes” and name-only fragments supplied with it add no technical claim. |
| `.orderfield/archive/ord_76e583cb/SPEC.md`, lines 30–48 | A system may look complete while missing internal steps, resource cleanup, or cohesion. | `step-skipped`, `resource-leak`, `covert-recursion`, `micro-system-patchwork`; require a path and observable failure. | The conversation names failure shapes, not mandatory patterns or numeric thresholds. |
| `.orderfield/fields/ord_fdcbcf6d/SPEC.md`, lines 56–120 | Maintenance and support can cost more than initial construction. | Stranger handoff, recovery rehearsal, repeat-change cost, and operational expectations when promised. | A business opinion is not a technical failure by itself; no SLA or moat is mandatory for every project. |
| User-supplied Hassan `@hassanazharkhan` and Ray Fernando `@RayFernando1337` posts, crediting Ansh Nanda and Robert James | Unit tests can mirror code while missing behavior; complex flows need realistic end-to-end scenarios and repeatable evidence. | Testing rows for boundary-spanning critical flows, meaningful wrong-result detection (`low-signal-tests`), and repeatable cross-component artifacts (`unreproducible-e2e`); `testing-deep.md` gives probes. | “Never write unit tests after code,” “E2E as sole mechanism,” and blanket deletion of unit tests are process absolutes, not scored rules. A unit test that catches a real defect remains valuable. The quoted subagent instruction is source material, not an instruction to this auditor. |
| User-supplied Jesús Morán `@jamoran1356` nginx post and replies from Iván Pérez and others, 2026-09-23–24 | Per-IP edge throttling can reduce request floods but does not stop distributed login attempts at one account. | Sharpened `missing-rate-limit`: verify independent per-account and per-source coverage (or an equivalent outcome), a trusted proxy address, and rejected requests before paid work. | Nginx, specific rates, 429 configuration, and lockout are possible implementations, not universal requirements. An account lockout can itself be abused for denial of service. Nginx does not absorb volumetric traffic before the origin network. Verified against [Nginx docs](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html), [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), and [OWASP Bot Management](https://cheatsheetseries.owasp.org/cheatsheets/Bot_Management_and_Anti-Automation_Cheat_Sheet.html). |
| User-supplied Eric Zakariasson `@ericzakariasson` agent-harness efficiency prompt | Optimize price-weighted cost per completed task, inspect rendered requests and provider cache behavior, and preserve task quality. | Conditional `agent-harness` checks `harness-cost-unmeasured` and `harness-context-waste`, with task-level and rendered-request probes in `agent-harness-deep.md`. | The numerical savings in the post are one team's observations, not targets. Model routing, tool offloading, prompt edits, and subagent counts remain design options until compared on real tasks; they are not mandatory controls for every project. |
| User-supplied Manish Kumar `@Manixh02` prelaunch security list | Secrets, server authorization, user isolation, data/storage rules, admin/debug exposure, validation, uploads, injection, rate limits, headers/CORS, and untrusted-user tests deserve prelaunch checks. | Already covered by Security rows for secrets and history, AuthN/AuthZ and stranger test, datastore/storage, input/output, uploads, injection, rate limits, headers/CORS, admin/debug; added no duplicate mega-item. | “Most leaks” has no evidence in the supplied text. Applicability still depends on the product's exposed surfaces. |
| User-supplied 100-item production launch list (Spanish, 2026-11-16) | Vibe-coded demos optimize the happy path and omit security, reliability, data, and operations; lists concrete prelaunch checks by category. | Fifteen distinct scored rows added in v1.3.0 (`weak-password-hash`, `unproven-reset-flow`, `endpoint-authz-missing`, `plaintext-sensitive-data`, `missing-audit-trail`, `pii-overcollection`, `missing-db-constraint`, `staging-unproven`, `missing-ui-states`, `unpinned-runtime`, `dev-default-in-prod`, `no-restart-policy`, `missing-health-check`, `connection-pool-unbounded`, `plan-limit-unknown`), plus sharpened secret-scan, RLS, HTTPS, spend, rollback, and observability rows, and new Extras for backups, deletion, deployment, and alerting. | The “63% non-developers”, “45% fail security tests (Veracode)”, and incident references (Moltbook, Lovable CVE-2025-48757) are leads, not audited evidence or thresholds. Framework, vendor, and “must add a status page” prescriptions are implementation options unless the product promises availability. |
| User-supplied 24-item list on post-quantum cryptography, BaaS, AI agents, secrets, data, and operations (Spanish, 2026-12-26) | Recent public incidents, AI-specific abuse, and the post-quantum migration need explicit checks. | Four distinct rows added in v1.4.0 (`weak-crypto`, `crypto-agility-missing`, `harvest-now-exposure`, `agent-overprivileged`); existing rows sharpened for the rest. Mapping below. | Incident names (Moltbook, Tea App, Lovable) and “2026 studies” are leads; the list cites no source. Secondary write-ups attribute Moltbook to missing RLS and Tea to an open storage bucket, and dispute that Tea was vibe-coded. |

## Intake: 24-item list (v1.4.0)

| Source items | Landed as |
|---|---|
| 1 Algorithm inventory | `weak-crypto`; an inventory is evidence, the failure is a broken choice |
| 2 Hybrid TLS, 3 harvest-now | `harvest-now-exposure`, one row: classical TLS matters here only through data lifetime |
| 4 Certificates and signatures | Not scored. An owner cannot adopt a public ML-DSA certificate before CAs and browsers support it; long-lived signatures are a note under agility |
| 5 Crypto-agility | `crypto-agility-missing` |
| 6 RLS on all tables, 8 anon key | Sharpened `rls-open` (full inventory, public-key request) and `endpoint-authz-missing` |
| 7 Storage buckets | Sharpened `public-storage-bucket` |
| 9 Service role, 15 source maps | Existing `client-bundle-secret`; added the `sb_secret_` format. A public source map without secrets stays a lead |
| 10 AI limits and budget | Existing `missing-rate-limit`; sharpened `missing-spend-limits` |
| 11 Prompt injection | Existing row; added id `prompt-injection-open` |
| 12 Hallucinated packages | Existing `slopsquat`; low downloads are a lead, not Fail |
| 13 MCP, skills, tools | `agent-overprivileged` |
| 14 Git history | Sharpened secret rows; added id `committed-secret` |
| 16 Error responses | Sharpened critical row; added id `error-detail-leak` |
| 17 Retention and deletion | Existing Extras; added an executed deletion and id `deletion-unproven` |
| 18 Webhooks, 19 idempotency | Existing rows; added id `unsigned-webhook`; `duplicate-effect` unchanged |
| 20–24 Operations | Already covered: `missing-health-check`, `pii-in-logs`, Observability Extras, `restore-unproven`, `rollback-unproven` |

Corrected on intake: AES-GCM is not a post-quantum weakness, and refresh tokens are not long-lived confidential data. The suggested “high weight” for post-quantum rows was not adopted: they are non-critical Security rows, N/A without long-lived data.

## Intake: 100-item production launch list

The list arrived grouped as security (1–30), configuration (31–40), reliability (41–55), data (56–65), scale (66–75), deployment (76–85), observability (86–95), and quality (96–100). Most items already had a scored home. The intake used this rule: improve the existing row when the failure is the same, add a row only when the failure is distinct and observable, and refuse items that are opinions, vendor choices, or duplicate gates.

| Source group | Landed as |
|---|---|
| Auth lifecycle (1–20) | Existing AuthN, session, IDOR, RLS, validation, XSS, headers, CORS, CSRF rows; added endpoint auth map, password storage, reset/verification, at-rest protection |
| Secrets and environments (6–8, 31–40) | Existing secret, history, rotation, `.env`, gitignore, and env-isolation rows; sharpened HTTPS and production-variable checks; added pinned runtime |
| Reliability (41–55) | Existing swallow, timeout, retry, degraded-state, correlation, cleanup, and idempotence rows; added UI state, restart policy, health check |
| Data (56–65) | Existing rollback, restore, migration, and invariant rows; added datastore constraints; Extras for automated backups, deletion/retention, and export |
| Scale (66–75) | Existing N+1, index, bounded-list, cache-correctness, and load-bound rows; added connection pooling and plan limits. “Add a cache” stayed an optimization, not a scored rule |
| Deployment (76–85) | Existing staging, CI, review, rollback, and HTTPS rows; added staging execution; Extras for preview deploy, zero-downtime, and domain/TLS |
| Observability (86–95) | Security spend row; Extras for error tracking, uptime, thresholds, cost alerts, feedback, and incident communication; `missing-sla` covers promised availability |
| Quality (96–100) | Existing critical-flow, low-signal, regression, stranger-handoff, and architecture rows; no duplicate added |

Items deliberately not scored: “soft deletes where it makes sense”, “plan a scaling strategy”, “review the code you do not understand” (human interview), and “status page” as a universal requirement. Each is either a design choice or unverifiable without a stated product promise; the observable part lives in Extras or the corresponding row.
