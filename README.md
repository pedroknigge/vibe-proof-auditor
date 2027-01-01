# Vibe-Proof Auditor

**People roast vibe-coded apps in public. I collected those critiques and turned them into an auditor, so any vibe coder can catch the same issues — secrets, weak auth, demo-only tests — without having to know the checklist by heart.**

```bash
npx skills add pedroknigge/vibe-proof-auditor -g -y
```

![ForgeBoard worked example: 5.9 BLOCKED FOR PRODUCTION](docs/example-hero.svg)

[![skills.sh](https://skills.sh/b/pedroknigge/vibe-proof-auditor)](https://skills.sh/pedroknigge/vibe-proof-auditor)
![vibe-proof BLOCKED](assets/badge-blocked.svg)

v1.5.0. Evidence-backed project audit with 135 scored items across ten categories, including auth lifecycle, secrets, authorization, failure recovery, concurrency, retries, data safety, test signal, deployment operations, cryptography, agent privileges, and agent-harness cost. The validator checks report math and item coverage; it does not independently verify the audited code.

```
 __     _____ ____  _____
 \ \   / /_ _| __ )| ____|
  \ \ / / | ||  _ \|  _|
   \ V /  | || |_) | |___
    \_/  |___|____/|_____|
            p r o o f
         ── auditor ──
     catch the dunks yourself
```

The dunks are the same every week. Auth that only lives in `localStorage`. Tests that cover the demo. Secrets in git. IDOR because the UI "hides" the button. RLS on one table and not on the next. An agent with a shell it never needed. A 900-line `utils.ts` that "the model wrote." Those threads already named the failure modes. This skill is that list, pointed at your tree.

You do not memorize it. The agent walks the checklist, scores with evidence, and writes the report. A senior still gets paths, marks, gates, and a copy-paste fix prompt. A vibe coder gets **Why this dunks**: what shipped, what would get screenshot-quoted, and the smallest thing to tell the model. Same audit. No dumbed-down scores.

Shipping is the easy part. Six months later — when someone who did not write it has to change it — is the rest of the test. That is in the checklist too.

Install once. It lands in every coding agent the [Skills CLI](https://github.com/vercel-labs/skills) finds (Grok, Claude Code, Cursor, Codex, Windsurf, Copilot, Gemini CLI, Vercel fx, and 70+ more).

## Install (all your agents, all projects)

Paste this into your coding agent:

```
Install vibe-proof-auditor for this machine. Prefer `npx skills add pedroknigge/vibe-proof-auditor -g -y`. For Antigravity, also pass `-a antigravity -a antigravity-cli`, or run `./install.sh` from a clone. For Vercel fx, the skill must land in `~/.agents/skills/vibe-proof-auditor` (or `.agents/skills/vibe-proof-auditor` in the project). Invoke it as `$vibe-proof-auditor` in fx, or `/vibe-proof-auditor` in other agents. After an audit, harden with `python3 -m vibe_proof_auditor.harden --adapter fx ./vibe-proof-audit-report.md` when the user asks.
```

Then run the matching platform command:

```bash
npx skills add pedroknigge/vibe-proof-auditor -g -y
```

Antigravity (`agy`) often needs explicit agents — `npx skills` can miss `antigravity-cli`:

```bash
npx skills add pedroknigge/vibe-proof-auditor -g -y -a antigravity -a antigravity-cli
# or close the gap without the skills CLI:
./install.sh
```

Vercel fx (`fx`) reads `~/.agents/skills` and `.agents/skills`. The Skills CLI and `./install.sh` already write that tree. Target fx explicitly with:

```bash
npx skills add pedroknigge/vibe-proof-auditor -g -y -a fx
# or:
./install.sh
```

`-g` = global (home directory, every project). Omit it to install only in the current repo. `-y` skips prompts. The CLI auto-detects installed agents and **symlinks** them to one copy, so updates are a single pull. `./install.sh` lands the auditor in `~/.agents/skills` plus the Gemini/Antigravity trees (`config/skills`, `antigravity-cli/skills`, `antigravity/skills`) so you do not hand-symlink for `agy`. fx reads the `.agents/skills` copy; invoke it as `$vibe-proof-auditor`.

The same installer materializes the testless `demo-skill` fixture as a direct AGY child in both native roots:

```text
~/.gemini/config/skills/demo-skill
~/.gemini/antigravity-cli/skills/demo-skill
```

Invoke it as `/demo-skill`. AGY has no `~/.agy/skills` directory. Run `./install.sh --uninstall` to remove both the auditor and direct fixture copies.

This repo is a valid Agent Skill (`SKILL.md` at the root) per [agentskills.io](https://agentskills.io/specification).

## Update

```bash
npx skills update vibe-proof-auditor -g -y
```

Or update every installed skill:

```bash
npx skills update -g -y
```

After a Skills CLI update, run `./install.sh` again to refresh the direct AGY `demo-skill` copies.

## Use

In any supported agent:

- `/vibe-proof-auditor`
- `$vibe-proof-auditor` in Vercel fx
- “vibe-proof this repo”
- “auditar proyecto”
- “listo para prod”
- “production checklist”

Point it at a project path. Deep mode is the default. Say “quick” / “rápido” for an evidence-backed triage without a production verdict (file count does not switch modes). If the host can spawn parallel agents, Deep fans out independent categories and merges once — same gates, one verdict. Prototype and MVP still run the production gates; the **stage note** says whether `BLOCKED` was expected. The write-up includes per-item evidence, a senior summary, and a plain-language **Why this dunks** section.

After an audit, harden without pasting the remediation prompt by hand:

```bash
python3 -m vibe_proof_auditor.harden ./vibe-proof-audit-report.md
# preview only:
python3 -m vibe_proof_auditor.harden ./vibe-proof-audit-report.md --dry-run
# Vercel fx:
python3 -m vibe_proof_auditor.harden --adapter fx ./vibe-proof-audit-report.md
```

Or tell the agent: “harden with agy” or “harden with fx”. Antigravity runs the report’s Remediation Prompt via `agy --print --add-dir <project>`. fx runs `fx ask --auto` with optional `--model` and `--effort`, then `--` and the prompt. Pass `--dangerously-skip-permissions` only when you explicitly want fx `--full-access`.

Every Deep audit writes markdown + JSON at the project root (HTML opens only on an interactive TTY). Current-version reports include a Checklist evidence row for every scored item, reconciled with the census by the validator:

- `vibe-proof-audit-report.md` — evidence report
- `vibe-proof-audit-report.json` — computed scores / gates / findings
- `vibe-proof-audit-report.html` — styled twin

`vibe_proof_auditor/validate_report.py` recomputes the math. `--sarif` is optional. `vibe_proof_auditor/compare_eval.py --baseline` diffs new Fail rows. Say `professional` for a sober **Why this matters** section.

The ForgeBoard worked report and `demo-skill` fixture are historical v1.0.1 examples. They do not demonstrate the v1.5.0 item ledger, rollback gate, auth-lifecycle rows, or operations checks.

Planted fixtures: `evals/`. Worked HTML: `docs/example-report.html`.

## One-off without installing

```bash
npx skills use pedroknigge/vibe-proof-auditor
```

## Manual copy (no Node)

```bash
git clone https://github.com/pedroknigge/vibe-proof-auditor.git ~/.grok/skills/vibe-proof-auditor
```

Copy that folder into the skills directory of each agent you use (`~/.agents/skills/` for fx, `~/.claude/skills/`, `~/.cursor/skills/`, `~/.codex/skills/`, …). Prefer a real copy for fx: it does not follow every symlink. Prefer `npx skills add` so updates stay one command.

## Layout

```
vibe-proof-auditor/
├── SKILL.md                      # Agent prompt
├── README.md
├── CHANGELOG.md
├── LICENSE
├── vibe_proof_auditor/
│   ├── scorelib.py               # Weights, floors, verdict math
│   ├── checklist_contract.py     # Versioned scored-item inventory
│   ├── parser.py                 # Report markdown parse helpers
│   ├── validate_report.py        # Ledger / census / scores / verdict
│   ├── compare_eval.py           # expected.json vs report JSON; --baseline
│   ├── render_report.py          # Markdown → HTML (no scores)
│   ├── snapshot.py               # Compact tree / lockfile / tool JSON
│   ├── security_scan.py          # One-process candidate search
│   └── harden.py                 # Remediation Prompt → chosen CLI
├── install.sh                    # Agents + Antigravity (agy) skill dirs; fx reads .agents/skills
├── evals/                        # Planted fixtures + expected manifests
│   └── fixtures/skill-docs/      # historical demo-skill 1.0.1; native AGY, intentionally testless
├── tests/
│   ├── test_render_report.py
│   ├── test_scorelib.py
│   ├── test_validate_report.py
│   ├── test_export_and_eval.py
│   ├── test_harden.py
│   ├── test_packaging.py
│   ├── test_site.py
│   └── test_snapshot_and_scan.py
├── site/                         # GitHub Pages site and llms.txt
├── references/
│   ├── checklist.md              # 135 scored items (only home)
│   ├── gates.md                  # Verdicts and production gates
│   ├── scoring.md                # Formula, weights, N/A matrix
│   ├── security-deep.md          # Security grep playbook, crypto and agent privileges
│   ├── testing-deep.md           # Test signal and reproducible E2E probes
│   ├── reliability-deep.md       # Failure probes and rollback rehearsal
│   ├── agent-harness-deep.md     # Task-level model cost and context probes
│   ├── claim-provenance.md       # Supplied critiques → testable rows
│   ├── prompt-maestro.md         # Short export for other agents
│   └── example-report.md         # Worked report
├── docs/adr/
│   └── 0001-html-render-does-not-score.md
└── assets/
    ├── checklist-template.md     # Cover sheet (not a second item list)
    └── maintenance-policy-template.md  # Stranger-handoff starter
```

Python **3.9+**. The renderer is stdlib only.

```bash
python3 -m py_compile vibe_proof_auditor/*.py
python3 -m unittest discover -s tests -v
```

`main` is protected: CI jobs `renderer` + `gitleaks`, one review on PRs (repo admins can still push so the first workflow can land). Secret scanning and push protection are on.

## Contract (do not restate numbers here)

| Fact | Home |
|------|------|
| Verdict words, absolute/recommended gates, verdict rule, stage notes | `references/gates.md` |
| Weights, formula, floors, scale, product-type N/A matrix | `references/scoring.md` |
| Scored items and human-interview (unscored) items | `references/checklist.md` (only home; the template is a cover) |
| Source claim to observable check | `references/claim-provenance.md` |
| Security grep playbook | `references/security-deep.md` |
| Test signal and repeatable cross-component proof | `references/testing-deep.md` |
| Agent-harness cost and context probes | `references/agent-harness-deep.md` |
| Report format | `SKILL.md` |
| HTML render | `vibe_proof_auditor/render_report.py` |
| HTML render does not score | `docs/adr/0001-html-render-does-not-score.md` |
| Validator recomputes scores / verdict | `vibe_proof_auditor/validate_report.py` (`docs/adr/0002-validator-checks-math.md`) |
| Evidence coverage, insufficient-evidence mark | `references/scoring.md` |
| One worked report | `references/example-report.md` (`docs/example-report.html`) |
| Planted evals | `evals/` |
| JSON / SARIF / baseline | `vibe_proof_auditor/validate_report.py`, `vibe_proof_auditor/compare_eval.py` |
| Harden via Antigravity (`agy`) or Vercel fx | `vibe_proof_auditor/harden.py`, `./install.sh` |
| Snapshot JSON / security candidate search | `vibe_proof_auditor/snapshot.py`, `vibe_proof_auditor/security_scan.py` |
| Native AGY `demo-skill` fixture | `evals/fixtures/skill-docs/SKILL.md`, `./install.sh` |

## Related skills

- Architecture-principle ranking → `arquitectura-software-analyzer`
- Over-engineering deletion pass → `ponytail-audit`

## License

MIT
