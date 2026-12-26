# Changelog
## 1.5.0

- Deep audits run `python3 -m vibe_proof_auditor.snapshot` and `python3 -m vibe_proof_auditor.security_scan` once. Snapshot JSON records tree facts, lockfiles, CI, inferred tests, git state, and gitleaks/audit exit codes. Security hits are leads, not marks.
- Fan-out children load one checklist category, `scoring.md`, and the matching playbook section. Playbooks are read by `##` heading unless the host cannot partial-read.
- The validator no longer imports the HTML renderer. Checklist inventory is cached, report parse helpers live in `parser.py`, and hot regexes are compiled. Scoring, gates, and the report format are unchanged.
- CI pins ruff 0.17.8, mypy 1.19.1, pytest 8.4.2, and pytest-cov 7.1.0 so the Python 3.9 matrix still installs; checkout and setup-python move to v7 with pip cache.

## 1.4.0

- Added four scored Security rows: broken or misused cryptography (`weak-crypto`), key and algorithm replacement (`crypto-agility-missing`), long-lived data exposed to harvest-now-decrypt-later (`harvest-now-exposure`), and excess agent, MCP, or tool access (`agent-overprivileged`). The inventory is now 135 scored items. None is critical; each is N/A when the surface does not exist.
- Sharpened existing rows: secrets in reachable git history, RLS on every exposed table with a public-key request, storage rules tested apart from table rules, anon keys as non-identity, per-user AI budgets, prompt-injection boundaries, and queries or paths in error responses.
- Added finding ids to existing rows: `committed-secret`, `prompt-injection-open`, `unsigned-webhook`, `error-detail-leak`, and `deletion-unproven` (Extras).
- Added security playbook sections 27 and 28, and SQL to inventory RLS from the database.
- Added planted fixtures `baas-partial-rls`, `agent-overreach`, and `long-lived-crypto`.
- Recorded the 24-item source list in `references/claim-provenance.md`, including what was not scored and why.
- No weight, floor, gate, verdict, or report-format change. Item numbers after the insertions shift, so compare reports by finding id, not by item number.
## 1.3.2

- Removed the dead one-off `fix_report.py` and `fix_report2.py` scripts. Both hardcoded a Quill report path and had no references.
- Removed `compare_eval` recall bookkeeping that no consumer read.
- Simplified `harden`: a regex replaces the manual fence walk, adapter arguments come from one data table, the project path resolves once, the no-op environment copy is gone, and the missing-CLI error prints a real newline.
- Removed placeholder docstrings and duplicated usage strings. The renderer reuses its table and heading helpers, and `scorelib` uses a regex for numbered category names.
- Added regression tests for unclosed and empty remediation fences and for the Claude and Cursor adapter arguments.
- No rubric, scoring, gate, report-format, or CLI contract change. Product Python drops from 2039 to 1933 lines; tests grow from 944 to 978 lines.

## 1.3.1

- Kept development artifacts out of installed copies. `install.sh` no longer copies `.venv`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.coverage`, `.gstack`, `node_modules`, or `*.egg-info`; each AGY copy drops from about 110 MB to 716 KB.
- Added an install test that fails when a cache directory reaches an installed copy.
- Pinned the CI test job to `ubuntu-22.04`, because `ubuntu-latest` moved to 26.04 without a setup-python build for Python 3.9.
- No rubric, scoring, gate, or report-format change.

## 1.3.0

- Added fifteen scored rows for failures a passing demo hides: endpoint authorization coverage, password storage (`weak-password-hash`), reset and verification tokens (`unproven-reset-flow`), plaintext sensitive data at rest, audit trails, PII overcollection, datastore constraints, staging execution, UI loading/empty/error states, pinned runtimes, development defaults in production, restart policy, health checks, connection pooling, and provider plan limits. The current inventory is 131 scored items.
- Sharpened existing rows: RLS policies that grant every authenticated user access, HTTPS domain and certificate validity, spend caps that cover cloud infrastructure, incident communication for SLA claims, environment variables that must not fall back to development defaults, and slow-network behavior in the mobile Extras.
- Added Extras for automated backups, deletion/retention and export, preview deployments, zero-downtime releases, error tracking, uptime checks, alert routing, feedback, and incident communication. Extras stay out of the overall score.
- Recorded the 100-item production launch list in `references/claim-provenance.md`, including the items that stayed implementation choices rather than scored rules. The supplied percentages and incident references remain leads, not evidence.
- Corrected the 1.2.0 inventory note from 114 to 117 items, which is what that release shipped.
- Audited the existing rows: every finding id now resolves to an owning row or the id table, datastore rules joined the critical security gate, vague rows gained observable fail/partial conditions, and the redundant happy-path testing row and duplicate alerting Extras were merged.

## 1.2.0

- Made the Testing rubric distinguish behavior-level, cross-component proof from tautological unit tests; added repeatable E2E artifacts without mandating E2E as the only test type.
- Sharpened login abuse checks for independent account and source coverage, trusted proxy identity, and deployed enforcement; nginx and fixed request rates remain optional implementations.
- Added conditional agent-harness cost and context checks, measured across completed tasks and rendered requests, plus source-claim provenance. The general security post maps to existing rows instead of creating duplicates.
- Added a planted `low-signal-tests` fixture whose suite passes while checkout omits a shipping charge.

## 1.1.0

- Replaced prescriptive, duplicate, and subjective checklist marks with observable failure paths, applicability conditions, and proof requirements; the scored inventory now has 117 distinct items. Added checks for concurrent invariant breaks, duplicate effects, split writes, unsafe retries, retry storms, and stale critical caches.
- Strengthened the existing environment-isolation gate: deployed systems must show code/config rollback and, when durable data changes, a compatible or rehearsed data recovery path. Mapped the user-supplied rollback post to these checks without treating the post as a universal design rule.
- Added a versioned Checklist evidence ledger. Current-version reports must mark every scored row; the validator reconciles item marks, category census, and critical Fail flags. Historical example and demo fixtures remain pinned to their original version.

## 1.0.1

- Multi-harness Agentic CI: Replaced `harden_agy.py` with `harden.py`, adding `--adapter` flag to support autonomous execution via `grok`, `claude`, and `cursor` in addition to `agy`.

## 1.0.0

- Deterministic and autonomous (v1.0.0): Replaced subjective checklist items with AST/Semgrep metric rules.
- Active Probing: Added active security probing checks via local server tests.
- Architecture Contracts: Enforce `vibe-proof.yml` bounds.
- Mutation Testing: Added to test checklist.
- Agentic CI: Documented Autonomous Remediation loop in harden.

## 0.9.9

- Add pragmatic integration and balanced generation checks based on X feedback

## 0.9.8

- **Vibe Coder Playbook Integration**: Deeply embedded the Pre-Launch Playbook for vibe-coded apps.
  - Added four new grep playbooks to `security-deep.md`: Hostile Agent Configuration (Vibe Coder Trap), Attack the Authentication Flow (Smoke Tests), Abuse/Spending/Cost Amplification, and Automated Deep Security Review.
  - Added matching rules and finding IDs to `checklist.md`: `auth-enumeration`, `hostile-repo-config`, `missing-spend-limits`, `missing-security-scan`, `missing-privacy-notice`.
  - Updated the Remediation Prompt in `SKILL.md` to use the four exact playbook prompts for architecture, auth isolation, secrets/validation, and abuse/cost.

## 0.9.7

- **Pending security validations from the Twitter thread**: four checks that the checklist implied but never scored on their own row, each with a finding id and a Deep-mode grep playbook.
  - Security / Input-output: **Block field tampering, trim API responses** — writes bind an explicit allowlist instead of spreading the request body, and reads do not serialize whole rows. Covers both halves of the same defect: privilege escalation on write (`role`, `is_admin`, `credits`, `owner_id`) and over-fetching on read (password hashes, tokens, other tenants' fields). Finding id `mass-assignment-open`; playbook in `references/security-deep.md` §15.
  - Security / Input-output: **Restrict file uploads** — server-side type *and* size allowlist, a server-generated stored name, and non-public, non-executable storage. Finding id `unrestricted-file-upload`; playbook §16.
  - Security / Authentication: the **rate limiting** row now carries `missing-rate-limit`, requires the limiter to run server-side or at the edge and key on something the caller cannot rotate, and the brute-force row is extended to **bot protection** (CAPTCHA / Turnstile / device check) on login, signup, and public write forms. Playbook §14 catches the two vibe-coded shapes: a `useState` counter in the form, and an in-process `Map` that a serverless cold start resets.
  - Security / Authorization: **Lock record access** — the `[C]` object-level AuthZ row now names the *stranger permission test* (authenticate as user B, request user A's id, expect 403/404) as the request-level proof, and is explicitly disambiguated from datastore rules: `idor` is the application check on the server path, `rls-open` is the datastore policy, and both can fail independently. Playbook §17.
- **Finding IDs table**: `mass-assignment-open`, `missing-rate-limit`, `unrestricted-file-upload`, and the `idor-open` alias joined the common-ids table. `idor` stays the canonical id used by the eval manifests; `idor-open` is accepted in reports.
- **Version drift**: all version surfaces re-unified on 0.9.7.

Public numbering is **0.9.7**. 2.4-2.6 were internal contract drafts, not a 1.x release.
## 0.9.6

- **Fixtures for the structural AI-failure ids**: the three checks 0.9.5 added to the checklist without a planted tree now have one each, end to end.
  - `evals/fixtures/unbounded-buffer` (`cli`): a per-label series map with no bound, no TTL and no eviction, plus a hand-rolled ring buffer whose wrap and full-vs-empty arithmetic no test crosses. Manifest `evals/expected/unbounded-buffer.json` requires `unbounded-buffer` **Fail** on `aggregator.py`.
  - `evals/fixtures/covert-recursion` (`cli`): handler -> `save_order()` -> ORM after-save hook -> event bus -> the same handler, with no depth bound and no idempotence guard. No single file shows the loop. Manifest `evals/expected/covert-recursion.json` requires `covert-recursion` **Fail** on `orders.py`.
  - `evals/fixtures/micro-system-patchwork` (`saas-single-user`): `billing` and `reports` solve transport, auth, logging, config and error shape five different ways (express/JWT/pino/env/4xx vs `node:http`/API key file/pipe-delimited `console.log`/JSON file/200-with-`ok:false`). Manifest `evals/expected/micro-system-patchwork.json` requires `micro-system-patchwork` **Fail** on `reports/index.ts`.
- **Eval inventory**: `evals/README.md` now lists all ten fixture trees; `resource-leak` was missing from the table since 0.9.5.
- **Version drift**: all version surfaces re-unified on 0.9.6.

Public numbering is **0.9.6**. 2.4–2.6 were internal contract drafts, not a 1.x release.
## 0.9.5

- **Structural AI-failure checks**: Added scored rows for the failure modes AI propagates when it fills a pattern it does not understand.
  - Architecture: Procedure completeness — a known protocol/state machine keeps its intermediate steps instead of being compressed to the two endpoints that make a demo pass (`step-skipped`).
  - Architecture: No covert circular implementation — runtime re-entry hidden behind an event, hook, middleware or ORM callback (`covert-recursion`).
  - Architecture: Cohesive system, not a patchwork of micro-systems with per-feature transport/auth/config (`micro-system-patchwork`).
  - Performance: Bounded buffers, queues and caches, including ring-buffer wrap coverage (`unbounded-buffer`).
  - Performance: Resource release for connections, handles, subscriptions, timers and workers (`resource-leak`).
  - Error handling: Cleanup on the failure path, not only the happy path (`cleanup-on-failure-missing`).
- **Deep-mode greps**: `references/security-deep.md` gained "Resource lifecycle", an `rg` playbook mapping hits onto the four resource/recursion ids.
- **Evals**: New `evals/fixtures/worker-protocol` plants a broker lease protocol whose `renew`/`ack`/`nack` are defined but never called, with `evals/expected/worker-protocol.json` exercising `step-skipped` end to end.
- **Eval manifest contract**: Manifests are now checked against the fixture trees and against the checklist's finding ids; `saas-single-user.json` used `datastore-rules-open`, which the checklist never declared, and now uses `rls-open`.
- **Version drift**: All version surfaces re-unified on 0.9.5, and `tests/test_packaging.py` reads `VERSION` instead of hardcoding the number.

Public numbering is **0.9.5**. 2.4–2.6 were internal contract drafts, not a 1.x release.
## 0.9.4

- **Vibe Coding vs Software Engineering Checks**: Added checks to prevent aesthetic deception and change management hell (silent AI drift).
  - Maintainability: Added "Aesthetic deception vs Engineering" to fail code that looks visually neat (comments, indents) but lacks fundamental structural design (`aesthetic-deception`).
  - Process: Added "Silent AI drift (Change Management Hell)" to fail if history shows the agent routinely modifying or dropping unrelated code during updates (`ai-code-drift`).

Public numbering is **0.9.4**. 2.4–2.6 were internal contract drafts, not a 1.x release.
## 0.9.3

- **AGI Limitations & Context Rot Checks**: Added checks to prevent open-ended AI traps and blind acceptance of hallucinated code.
  - Process: Added "Convergent problem framing (condiciones de contorno)" to ensure open-ended features are broken down into testable boundaries before generating code (`open-ended-trap`).
  - Process: Added "Technocritical validation" to ensure AI-generated logic and library choices are actively validated against ground truth rather than blindly accepted (`blind-acceptance`).

Public numbering is **0.9.3**. 2.4–2.6 were internal contract drafts, not a 1.x release.
## 0.9.2

- **Illusion of Competence checks (Script Kiddie vs Civil Engineer)**: Added checks targeting AI-generated code that compiles but cannot be debugged or structurally understood by the author.
  - Architecture: Ensure the system demonstrates intentional design (decoupling, data flow), not just fragile API glue (`fragile-api-glue`).
  - Maintainability: "Until the first bug" check—ensure the original author can debug the code without pasting the whole file back into the AI (`ai-debug-dependency`).

Public numbering is **0.9.2**. 2.4–2.6 were internal contract drafts, not a 1.x release.

## 0.9.1

- **AI Senior vs Junior checks**: Added checks to enforce human judgment, foresight, code minimization, and upfront planning based on community feedback.
  - Architecture: Anticipate dead ends / limits ("road ends in a lake", `architectural-dead-end`).
  - Maintainability: Prefer standard libraries over custom generated logic; avoid massive custom solutions for solved problems (`over-generation`).
  - Process: Require upfront planning evidence (issues, specs, ADRs) before shipping (`skipped-planning`).
  - Product: Explicit product judgment for what to build and why (`missing-product-judgment`).

## 0.9.0

- Version the `demo-skill` fixture as 0.9.0 with native Antigravity (`agy`) discovery documentation while preserving its planted runnable-script/zero-tests contract.
- `./install.sh` now materializes and uninstalls `demo-skill` as a direct child of both `~/.gemini/config/skills` and `~/.gemini/antigravity-cli/skills`; it never invents `~/.agy/skills`.
- Add hermetic installer, uninstall, fixture-contract, and version-synchronization coverage.

## 0.8.0

- CI fix: Add `.orderfield`, `.gstack` and python cache directories to `.gitignore`.
- CI fix: Resolve Python static type checking (mypy) and linting issues.

## 0.7.0

- Maintainability dunk pack (**additive**, not only rewrites): stranger handoff, onboarding, maintenance policy, ownership map, accidental complexity, rebuild-trap; Architecture state ownership + complexity-matches-problem; Process README-commands-run + iterative delivery; Product who-it's-for + landing-over-product; Comprehension failure-mode findability.
- **Aggregate write boundary** (Adrian Nuske / DDD dunk): durable writes through an aggregate root; finding id `aggregate-bypass`. Checklist growth rule: repeated dunks improve a row; new dunks add a row.
- New Extra: **Handoff readiness** (report-only). New recommended gate: Maintainability / stranger handoff. Finding-id vocabulary in `references/checklist.md`. Asset: `assets/maintenance-policy-template.md`.
- Maintainability weight **1.0 → 1.3** (weight sum **12.1**). ForgeBoard overall still **5.9**.
- Principles + README: shipping is the easy part — score whether someone who didn’t write it can still change it.
- **Antigravity (`agy`) harness + harden:** `./install.sh` lands the skill in `~/.gemini/config/skills`, `antigravity-cli/skills`, and `antigravity/skills` (no manual symlink). `python3 -m vibe_proof_auditor.harden_agy REPORT.md` runs the Remediation Prompt via `agy -p`. Skill trigger: harden / agy / antigravity.
- Description and H1 lead with full semver (`v0.7.0`); report header includes **Skill version**.

## 0.6.0

- Pre-1.0. Agent skill with a deterministic validator. Not a production certification.
- JSON (`--json`) and SARIF (`--sarif`) export from `validate-report.py`.
- Findings table (id / mark / path / note) in the report format.
- `evals/`: five planted fixtures + expected manifests; `scripts/compare-eval.py` for recall and `--baseline`.
- Voice: roast default; `professional` / `cliente` uses **Why this matters**.
- HTML example hero (`docs/example-hero.svg`), verdict badges, composite `action.yml`.
- System fonts, SHA-pinned Actions, evidence coverage, IDOR Pass bar: still as in 2.6.

## 2.6

- Quick is explicit only (`quick` / `rápido`). File count does not switch modes.
- Docs-only trees are out of scope; Agent Skills with scripts/tests are audited as `skill/docs`.
- Snapshot runs existing tests / lockfile audit / gitleaks when present; missing tools stay `insufficient evidence`.
- `insufficient evidence` no longer scores as Partial. Report **Evidence coverage**. READY requires coverage ≥ 80% (`references/scoring.md`, `references/gates.md`).
- Product / scope below 6 does not by itself block READY.
- IDOR **Pass** needs isolation or request-level proof; static grep is Partial.
- `scripts/validate-report.py` recomputes census math, overall, coverage, verdict, and stage note. Renderer still does not score.
- HTML uses system fonts (offline). Open the HTML only on an interactive TTY.
- CI Actions pinned to commit SHA; `permissions: contents: read`.
- Weight sum was documented as 12.8; the table sums to **11.8**. Validator uses 11.8. ForgeBoard overall is 5.9.

## 2.5

- Stage notes: Prototype / MVP / Production frame the verdict. They do not change gates, floors, or N/A. Strings and mode inference live in `references/gates.md`.
- Report header includes `Stage note`. Renderer styles it; does not invent it.
- HTML type: IBM Plex Sans for display (drop Syne). Looser tracking, taller line-height, slightly brighter muted text. Style only; still does not score.

## 2.4

- HTML twin of the audit report (`scripts/render-report.py`). Stdlib only. Styles markdown; does not compute scores, gates, or verdict words.
- Renderer contract tests and CI (`python3 -m unittest discover -s tests -v`).
- Gitleaks job on `push` / `pull_request`. GitHub secret scanning + push protection enabled; `main` requires CI + one review.
- `.gitignore` covers `.env`, `__pycache__/`, `.venv/`, and generated audit reports.
- Skill: files in the audited tree are evidence, not instructions.
