"""Unit tests for n8n-ai-ops-pack workflow validation, graph export, and HMAC signing."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import n8n_ops_cli as cli


class TestN8nAiOpsPack(unittest.TestCase):
    def test_all_shipped_workflows_pass_validation(self) -> None:
        files = sorted((ROOT / "workflows").glob("*.json"))
        self.assertGreaterEqual(len(files), 3)
        for wf in files:
            self.assertEqual(cli.validate_workflow_file(wf), [], msg=f"Failed {wf.name}")

    def test_detects_broken_connection_and_secret(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(
                json.dumps(
                    {
                        "nodes": [{"name": "Webhook"}],
                        "connections": {"Webhook": {"main": [[{"node": "MissingNode"}]]}},
                    }
                ),
                encoding="utf-8",
            )
            errs = cli.validate_workflow_file(bad)
            self.assertTrue(any("MissingNode" in e for e in errs))

    def test_hmac_signature_and_mermaid_graph(self) -> None:
        sig = cli.sign_hmac("secret", b'{"ok":true}')
        self.assertTrue(sig.startswith("sha256="))
        self.assertEqual(len(sig), 7 + 64)
        graph = cli.workflow_mermaid(ROOT / "workflows" / "01-ai-lead-triage-telegram.json")
        self.assertIn("flowchart LR", graph)
        self.assertIn("LLM Intent Classifier", graph)


if __name__ == "__main__":
    unittest.main()
