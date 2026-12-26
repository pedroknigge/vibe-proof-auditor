# Performance audit — vibe-proof-auditor 1.5.0

Date: 2026-12-26. Machine: local Python 3.11.15, `PYTHONDONTWRITEBYTECODE=1`.

The skill has no runtime third-party libraries. Adding packages would raise memory. The 10x–100x target applies to the Deep audit loop, not to CPython startup.

## Baseline (1.4.0, before this change)

| Axis | Value |
|------|--------|
| `validate` current report, in process | 3.839 ms |
| `render_html` example | 2.597 ms |
| CLI validate | 40–50 ms, RSS ~20 MB |
| `unittest discover` | 2.23 s, 62 tests, RSS ~29 MB |
| Deep reference preload | ~160 KB (`references/*.md` 162605 bytes) |
| Security playbook | 36 bash blocks, ~111 `rg` commands |

Hot path: `validate` parsed `checklist.md` twice; regexes compiled on each call; validator imported renderer CSS.

## After (1.5.0)

| Axis | Value | Versus baseline |
|------|--------|-----------------|
| `validate` current report, in process | 0.622 ms | 6.2x faster; target ≤1.5 ms met |
| `render_html` example | 1.824 ms | 1.4x faster |
| CLI validate | 50 ms, RSS 21037056 bytes (~20 MB) | same CPython floor |
| `unittest discover` | 1.61 s, 69 tests, RSS ~29 MB | suite grew; wall time varies |
| Snapshot of this repo | 163 ms, JSON 1666 bytes, 366 files | one process |
| Security scan of this repo | 498 ms, 204 hits, JSON 46696 bytes | one process |
| Security scan of `long-lived-crypto` | 8.5 ms, 6 hits | finds `md5`, `random.randrange`, AES/RSA |
| Agent security searches | 1 `security_scan` process | ~111x fewer search invocations |

## Fan-out reference load

Coordinator still loads `checklist.md` + `scoring.md`.

| Child | Bytes | Versus 144366 byte Deep preload |
|-------|------:|--------------------------------:|
| Comprehension: category + scoring | 13378 | 10.8x less |
| Testing: category + scoring + `testing-deep.md` | 18027 | 8.0x less |
| Security: category + scoring + largest playbook section | 35765 | 4.0x less |

Security is the heavy category (19580 bytes). That child does not reach 10x. Smaller categories do.

## What did not reach 10x–100x

- CLI validate/render stay near 50 ms because CPython startup dominates a sub-millisecond job.
- CLI RSS stays near 20 MB. That is the interpreter, not report data. Traced validate heap was ~314 KiB before this change.
- In-process validate is 6.2x, not 10x. The remaining time is table parse and 135 ledger rows.
- Security fan-out context is 4x, not 10x, because that category is large.

## Checks

- `python3 -m unittest discover -s tests`: 69 tests, OK
- `ruff check` / `ruff format --check`: pass
- `mypy vibe_proof_auditor tests`: pass
- `pytest --cov=vibe_proof_auditor tests/`: 69 passed

Hits from `security_scan` remain leads. Scoring, gates, and the report format did not change.
