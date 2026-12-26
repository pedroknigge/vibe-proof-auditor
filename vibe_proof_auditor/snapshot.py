"""Compact project snapshot for a vibe-proof audit.

Stdlib only. Records tree facts, manifests, inferred test commands, git
state, and exit codes of secret/dependency tools. Does not read file
contents into the payload and does not assign Pass or Fail.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".next",
    "dist",
    "build",
    "coverage",
    ".coverage",
    "target",
    ".turbo",
    ".cache",
}

LOCKFILES = (
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lockb",
    "poetry.lock",
    "Pipfile.lock",
    "uv.lock",
    "Cargo.lock",
    "go.sum",
    "composer.lock",
    "Gemfile.lock",
)

MANIFESTS = (
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "Pipfile",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "composer.json",
    "SKILL.md",
)

CI_FILES = (
    ".github/workflows",
    ".gitlab-ci.yml",
    "azure-pipelines.yml",
    "Jenkinsfile",
    ".circleci/config.yml",
)

TOOL_TIMEOUT = 30
LARGEST_LIMIT = 8
TREE_LIMIT = 40


def _which(name: str) -> str | None:
    return shutil.which(name)


def _run(argv: list[str], cwd: Path) -> dict[str, object]:
    try:
        proc = subprocess.run(
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=TOOL_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ran": False, "exit": None, "error": str(exc)}
    return {"ran": True, "exit": proc.returncode, "error": ""}


def _walk(root: Path) -> tuple[dict[str, int], list[tuple[int, str]], list[str], int]:
    counts: dict[str, int] = {}
    largest: list[tuple[int, str]] = []
    top: list[str] = []
    files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        rel_dir = Path(dirpath).relative_to(root)
        if rel_dir == Path("."):
            top = sorted(dirnames + filenames)[:TREE_LIMIT]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                size = path.stat().st_size
            except OSError:
                continue
            files += 1
            suffix = path.suffix.lower() or "(none)"
            counts[suffix] = counts.get(suffix, 0) + 1
            rel = str(path.relative_to(root))
            largest.append((size, rel))
            if len(largest) > LARGEST_LIMIT * 4:
                largest = sorted(largest, reverse=True)[:LARGEST_LIMIT]
    largest = sorted(largest, reverse=True)[:LARGEST_LIMIT]
    return counts, largest, top, files


def _existing(root: Path, names: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for name in names:
        path = root / name
        if path.exists():
            found.append(name)
    return found


def _ci_paths(root: Path) -> list[str]:
    found: list[str] = []
    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        found.extend(
            str(path.relative_to(root)) for path in sorted(workflows.glob("*.yml"))
        )
        found.extend(
            str(path.relative_to(root)) for path in sorted(workflows.glob("*.yaml"))
        )
    for name in CI_FILES[1:]:
        if (root / name).exists():
            found.append(name)
    return found


def _package_test_script(root: Path) -> str:
    package = root / "package.json"
    if not package.is_file():
        return ""
    try:
        data = json.loads(package.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return ""
    scripts = data.get("scripts") if isinstance(data, dict) else None
    if isinstance(scripts, dict) and scripts.get("test"):
        if (root / "pnpm-lock.yaml").is_file():
            return "pnpm test"
        if (root / "yarn.lock").is_file():
            return "yarn test"
        return "npm test"
    return ""


def _python_test_command(root: Path) -> str:
    if (root / "pyproject.toml").is_file() or (root / "pytest.ini").is_file():
        return "python3 -m pytest"
    tests = root / "tests"
    if tests.is_dir():
        return "python3 -m unittest discover -s tests"
    return ""


def infer_test_command(root: Path) -> str:
    return (
        _package_test_script(root)
        or _python_test_command(root)
        or ("cargo test" if (root / "Cargo.toml").is_file() else "")
        or ("go test ./..." if (root / "go.mod").is_file() else "")
    )


def _git_state(root: Path) -> dict[str, object]:
    git = _which("git")
    if git is None:
        return {"available": False}
    inside = _run([git, "rev-parse", "--is-inside-work-tree"], root)
    if inside.get("exit") != 0:
        return {"available": True, "inside": False}
    head = subprocess.run(
        [git, "rev-parse", "--short", "HEAD"],
        cwd=str(root),
        capture_output=True,
        text=True,
        timeout=TOOL_TIMEOUT,
        check=False,
    )
    shallow = subprocess.run(
        [git, "rev-parse", "--is-shallow-repository"],
        cwd=str(root),
        capture_output=True,
        text=True,
        timeout=TOOL_TIMEOUT,
        check=False,
    )
    status = subprocess.run(
        [git, "status", "--porcelain"],
        cwd=str(root),
        capture_output=True,
        text=True,
        timeout=TOOL_TIMEOUT,
        check=False,
    )
    dirty = [line for line in status.stdout.splitlines() if line.strip()]
    return {
        "available": True,
        "inside": True,
        "head": (head.stdout or "").strip(),
        "shallow": (shallow.stdout or "").strip() == "true",
        "dirty_count": len(dirty),
    }


def _tool(name: str, argv: list[str] | None, root: Path) -> dict[str, object]:
    if argv is None:
        return {"status": "insufficient evidence", "reason": f"{name} not applicable"}
    binary = _which(argv[0])
    if binary is None:
        return {
            "status": "insufficient evidence",
            "reason": f"{argv[0]} not on PATH",
        }
    result = _run([binary, *argv[1:]], root)
    if not result["ran"]:
        return {
            "status": "insufficient evidence",
            "reason": str(result["error"]),
        }
    return {"status": "ran", "exit": result["exit"], "command": argv}


def _audit_tool(root: Path, lockfiles: list[str]) -> dict[str, object]:
    if "pnpm-lock.yaml" in lockfiles:
        return _tool("pnpm-audit", ["pnpm", "audit", "--json"], root)
    if "yarn.lock" in lockfiles:
        return _tool("yarn-audit", ["yarn", "audit", "--json"], root)
    if "package-lock.json" in lockfiles:
        return _tool("npm-audit", ["npm", "audit", "--json"], root)
    if "Cargo.lock" in lockfiles:
        return _tool("cargo-audit", ["cargo", "audit"], root)
    if (
        any(name in lockfiles for name in ("poetry.lock", "Pipfile.lock", "uv.lock"))
        or (root / "requirements.txt").is_file()
    ):
        if _which("pip-audit"):
            return _tool("pip-audit", ["pip-audit"], root)
        return _tool("pip-audit", ["pip", "audit"], root)
    return {
        "status": "insufficient evidence",
        "reason": "no lockfile for a dependency audit",
    }


def snapshot(root: Path) -> dict[str, object]:
    root = root.resolve()
    counts, largest, top, files = _walk(root)
    lockfiles = _existing(root, LOCKFILES)
    env_example = [
        name
        for name in (".env.example", ".env.sample", "env.example")
        if (root / name).is_file()
    ]
    gitleaks_argv = ["gitleaks", "detect", "--redact", "--no-banner"]
    return {
        "schema": "vibe-proof-snapshot/1",
        "project": str(root),
        "files": files,
        "extensions": dict(
            sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        ),
        "top": top,
        "largest": [{"path": path, "bytes": size} for size, path in largest],
        "manifests": _existing(root, MANIFESTS),
        "lockfiles": lockfiles,
        "ci": _ci_paths(root),
        "env_example": env_example,
        "env_tracked_hint": (root / ".env").is_file(),
        "test_command": infer_test_command(root),
        "git": _git_state(root),
        "tools": {
            "gitleaks": _tool("gitleaks", gitleaks_argv, root),
            "dependency_audit": _audit_tool(root, lockfiles),
        },
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in {"-h", "--help"}:
        print(
            "usage: python3 -m vibe_proof_auditor.snapshot PROJECT [--json]",
            file=sys.stderr,
        )
        return 2
    as_json = "--json" in argv[1:]
    args = [item for item in argv[1:] if item != "--json"]
    if len(args) != 1:
        print(
            "usage: python3 -m vibe_proof_auditor.snapshot PROJECT [--json]",
            file=sys.stderr,
        )
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print(f"error: project not found: {root}", file=sys.stderr)
        return 1
    payload = snapshot(root)
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"{payload['project']}: {payload['files']} files")
        print(f"test: {payload['test_command'] or '(none inferred)'}")
        lockfiles = payload["lockfiles"]
        names = [str(name) for name in lockfiles] if isinstance(lockfiles, list) else []
        print(f"lockfiles: {', '.join(names) or '(none)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
