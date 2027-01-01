#!/usr/bin/env python3
"""harden: extract remediation prompt and build argv. Stdlib only."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vibe_proof_auditor import harden

EXAMPLE = ROOT / "references" / "example-report.md"


class HardenTests(unittest.TestCase):
    def test_extract_from_example_report(self) -> None:
        text = EXAMPLE.read_text(encoding="utf-8")
        prompt = harden.extract_remediation_prompt(text)
        self.assertIn("BLOCKED FOR PRODUCTION", prompt)
        self.assertIn("Enable RLS", prompt)
        self.assertNotIn("```", prompt)

    def test_missing_section_raises(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            harden.extract_remediation_prompt("# No remediation here\n")
        self.assertIn("Remediation Prompt", str(ctx.exception))

    def test_unclosed_fence_raises(self) -> None:
        text = "## Remediation Prompt\n```bash\nfix\n"
        with self.assertRaises(ValueError) as ctx:
            harden.extract_remediation_prompt(text)
        self.assertIn("never closed", str(ctx.exception))

    def test_empty_fence_raises(self) -> None:
        text = "## Remediation Prompt\n```bash\n\n```\n"
        with self.assertRaises(ValueError) as ctx:
            harden.extract_remediation_prompt(text)
        self.assertIn("empty", str(ctx.exception))

    def test_build_adapter_argv_prompt_first_adapters(self) -> None:
        cases = (
            ("claude", "claude", "--acceptEdits"),
            ("cursor", "cursor-agent", "auto-edit"),
        )
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            for adapter, binary, flag in cases:
                with self.subTest(adapter=adapter):
                    argv = harden.build_adapter_argv(
                        adapter,
                        "fix",
                        project=project,
                        model="m",
                        effort=None,
                        skip_permissions=False,
                    )
                    self.assertEqual(argv[0], binary)
                    self.assertEqual(argv[2], "fix")
                    self.assertIn(flag, argv)
                    self.assertEqual(argv[-2:], ["--model", "m"])

    def test_build_adapter_argv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            argv = harden.build_adapter_argv(
                "agy",
                "fix the P0",
                project=project,
                model="gemini-3",
                effort="high",
                skip_permissions=True,
            )
        self.assertEqual(argv[0], "agy")
        self.assertIn("--print", argv)
        self.assertIn("--add-dir", argv)
        self.assertIn(str(project.resolve()), argv)
        self.assertIn("--model", argv)
        self.assertIn("gemini-3", argv)
        self.assertIn("--effort", argv)
        self.assertIn("high", argv)
        self.assertIn("--dangerously-skip-permissions", argv)
        self.assertEqual(argv[-1], "fix the P0")

    def test_build_adapter_fx_defaults_to_auto(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            argv = harden.build_adapter_argv(
                "fx",
                "fix the P0",
                project=project,
                model=None,
                effort=None,
                skip_permissions=False,
            )
        self.assertEqual(argv[:2], ["fx", "ask"])
        self.assertIn("--auto", argv)
        self.assertNotIn("--full-access", argv)
        self.assertNotIn("-p", argv)
        self.assertNotIn("--cwd", argv)
        self.assertNotIn("--model", argv)
        self.assertNotIn("--effort", argv)
        self.assertEqual(argv[-2:], ["--", "fix the P0"])

    def test_build_adapter_fx_model_effort_and_full_access(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            argv = harden.build_adapter_argv(
                "fx",
                "-fix",
                project=project,
                model="google/gemini-4-neon",
                effort="high",
                skip_permissions=True,
            )
        self.assertEqual(argv[0], "fx")
        self.assertEqual(argv[1], "ask")
        self.assertEqual(argv[argv.index("--model") + 1], "google/gemini-4-neon")
        self.assertEqual(argv[argv.index("--effort") + 1], "high")
        self.assertIn("--full-access", argv)
        self.assertNotIn("--auto", argv)
        self.assertEqual(argv[-2:], ["--", "-fix"])

    def test_build_adapter_grok(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            argv = harden.build_adapter_argv(
                "grok",
                "fix",
                project=project,
                model="grok-4.6",
                effort=None,
                skip_permissions=False,
            )
        self.assertEqual(argv[0], "grok")
        self.assertIn("--always-approve", argv)
        self.assertIn("grok-4.6", argv)
        self.assertEqual(argv[2], "fix")

    def test_print_prompt_cli(self) -> None:
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        with redirect_stdout(buf):
            code = harden.main([str(EXAMPLE), "--print-prompt"])
        self.assertEqual(code, 0)
        self.assertIn("Enable RLS", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
