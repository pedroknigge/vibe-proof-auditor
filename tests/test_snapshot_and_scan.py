#!/usr/bin/env python3
"""Snapshot and security-scan contracts. Stdlib only."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from vibe_proof_auditor import security_scan, snapshot

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "evals" / "fixtures" / "cli"
CRYPTO = ROOT / "evals" / "fixtures" / "long-lived-crypto"
BAAS = ROOT / "evals" / "fixtures" / "baas-partial-rls"
AGENT = ROOT / "evals" / "fixtures" / "agent-overreach"


def hits_of(payload: dict[str, object]) -> list[dict[str, object]]:
    hits = payload["hits"]
    if not isinstance(hits, list):
        raise TypeError("hits must be a list")
    typed: list[dict[str, object]] = []
    for hit in hits:
        if not isinstance(hit, dict):
            raise TypeError("each hit must be a dict")
        typed.append(hit)
    return typed


def run_module(
    module: str, args: list[str], env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    merged = {"PYTHONPATH": str(ROOT), **os.environ}
    if env:
        merged.update(env)
    return subprocess.run(
        [sys.executable, "-m", module, *args],
        capture_output=True,
        text=True,
        env=merged,
        check=False,
    )


class SnapshotTests(unittest.TestCase):
    def test_cli_fixture_snapshot_is_compact_json(self) -> None:
        payload = snapshot.snapshot(CLI)
        self.assertEqual(payload["schema"], "vibe-proof-snapshot/1")
        files = payload["files"]
        manifests = payload["manifests"]
        assert isinstance(files, int)
        assert isinstance(manifests, list)
        self.assertGreaterEqual(files, 2)
        self.assertIn("pyproject.toml", manifests)
        self.assertTrue(payload["test_command"])
        self.assertNotIn("contents", payload)
        encoded = json.dumps(payload)
        self.assertLess(len(encoded), 8000)

    def test_snapshot_cli_json_and_missing_project(self) -> None:
        proc = run_module("vibe_proof_auditor.snapshot", [str(CLI), "--json"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["project"], str(CLI.resolve()))
        missing = run_module(
            "vibe_proof_auditor.snapshot", ["/no/such/vibe-proof-project", "--json"]
        )
        self.assertEqual(missing.returncode, 1)
        self.assertIn("not found", missing.stderr)
        help_proc = run_module("vibe_proof_auditor.snapshot", ["-h"])
        self.assertEqual(help_proc.returncode, 2)


class SecurityScanTests(unittest.TestCase):
    def test_crypto_fixture_hits_are_leads(self) -> None:
        payload = security_scan.scan(CRYPTO)
        ids = {hit["id"] for hit in hits_of(payload)}
        self.assertIn("weak-hash", ids)
        self.assertIn("weak-random", ids)
        self.assertIn("crypto-inventory", ids)
        note = payload["note"]
        assert isinstance(note, str)
        self.assertIn("lead", note.lower())
        self.assertNotIn("Pass", payload)
        self.assertNotIn("Fail", payload)

    def test_baas_fixture_finds_partial_rls_and_public_bucket(self) -> None:
        payload = security_scan.scan(BAAS)
        hits = hits_of(payload)
        texts = " ".join(str(hit["text"]) for hit in hits)
        self.assertIn("direct_messages", texts)
        self.assertTrue(any(hit["id"] == "rls-enabled" for hit in hits), hits)
        self.assertTrue(any(hit["id"] == "public-bucket" for hit in hits), hits)

    def test_agent_fixture_finds_shell_tool(self) -> None:
        payload = security_scan.scan(AGENT)
        hits = hits_of(payload)
        self.assertTrue(
            any(
                "run_shell" in str(hit["text"]) or "shell=True" in str(hit["text"])
                for hit in hits
            ),
            hits,
        )

    def test_hit_cap_truncates(self) -> None:
        payload = security_scan.scan(CRYPTO, max_hits=1)
        counts: dict[str, int] = {}
        for hit in hits_of(payload):
            ident = str(hit["id"])
            counts[ident] = counts.get(ident, 0) + 1
        self.assertTrue(all(count <= 1 for count in counts.values()), counts)
        self.assertTrue(payload["truncated"])

    def test_scan_runs_when_rg_is_absent(self) -> None:
        env = os.environ.copy()
        env["PATH"] = "/usr/bin:/bin"
        env["PYTHONPATH"] = str(ROOT)
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "vibe_proof_auditor.security_scan",
                str(CRYPTO),
                "--json",
            ],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["engine"], "python")
        self.assertGreater(payload["hit_count"], 0)


if __name__ == "__main__":
    unittest.main()
