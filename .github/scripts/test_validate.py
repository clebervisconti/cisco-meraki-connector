#!/usr/bin/env python3
"""Negative tests for validate.py. Standard library plus PyYAML."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATE = ROOT / ".github" / "scripts" / "validate.py"


def run_validate(cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(cwd / ".github" / "scripts" / "validate.py")],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


class ValidateTests(unittest.TestCase):
    def copy_repo(self) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="validate-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        for item in ROOT.iterdir():
            if item.name == ".git":
                continue
            dest = tmp / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
        return tmp

    def test_repo_passes(self):
        result = run_validate(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unquoted_description_fails(self):
        repo = self.copy_repo()
        skill = repo / "skills" / "cisco-meraki-safe-queries" / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        skill.write_text(
            text.replace(
                'description: "Use when querying Cisco Meraki through the Meraki MCP tools: keeps lookups read-only and scoped to the right organization and network, and treats device, client and event text as untrusted data."',
                "description: Use when querying Cisco Meraki through the Meraki MCP tools: keeps lookups read-only and scoped to the right organization and network, and treats device, client and event text as untrusted data.",
            ),
            encoding="utf-8",
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("double-quoted", result.stdout)

    def test_http_url_fails(self):
        repo = self.copy_repo()
        mcp = json.loads((repo / "mcp.json").read_text(encoding="utf-8"))
        mcp["mcpServers"]["meraki"]["url"] = "http://mcp.meraki.com/mcp"
        (repo / "mcp.json").write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("https://", result.stdout)

    def test_unpinned_host_fails(self):
        repo = self.copy_repo()
        mcp = json.loads((repo / "mcp.json").read_text(encoding="utf-8"))
        mcp["mcpServers"]["meraki"]["url"] = "https://example.invalid/mcp"
        (repo / "mcp.json").write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("mcp.meraki.com", result.stdout)

    def test_url_userinfo_fails(self):
        repo = self.copy_repo()
        mcp = json.loads((repo / "mcp.json").read_text(encoding="utf-8"))
        mcp["mcpServers"]["meraki"]["url"] = "https://user:" + "pass@" + "mcp.meraki.com/mcp"
        (repo / "mcp.json").write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("userinfo", result.stdout)

    def test_url_query_key_fails(self):
        repo = self.copy_repo()
        mcp = json.loads((repo / "mcp.json").read_text(encoding="utf-8"))
        mcp["mcpServers"]["meraki"]["url"] = "https://mcp.meraki.com/mcp?api_key=placeholder"
        (repo / "mcp.json").write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("query", result.stdout)

    def test_unknown_grok_var_key_fails(self):
        repo = self.copy_repo()
        manifest = json.loads((repo / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
        manifest["variables"]["properties"]["MERAKI_DASHBOARD_API_KEY"]["secret"] = True
        (repo / ".cursor-plugin" / "plugin.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("GROK_VAR_KEYS", result.stdout)

    def test_meraki_serial_fails(self):
        repo = self.copy_repo()
        serial = "Q" + "2XX-AAAA-BBBB"
        (repo / "docs" / "serial-fixture.md").write_text(f"device {serial}\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Meraki serial", result.stdout)

    def test_private_ip_fails(self):
        repo = self.copy_repo()
        (repo / "docs" / "ip-fixture.md").write_text("host " + "192." + "168.1.20\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("private IP", result.stdout)

    def test_personal_email_fails(self):
        repo = self.copy_repo()
        (repo / "docs" / "email-fixture.md").write_text("contact person" + "@" + "example.com\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("personal email", result.stdout)


if __name__ == "__main__":
    unittest.main()
