"""Every subagent runs from a written role file, so that no instructions are typed during a run."""

import re
import unittest
from pathlib import Path

from studio import plan

ROOT = Path(__file__).resolve().parent.parent
ROLES = ("writer", "director", "builder", "critic")
SECTIONS = ("## Reads", "## Writes", "## Never", "## Report")


class RoleFiles(unittest.TestCase):
    def test_each_role_says_what_it_reads_writes_must_not_do_reports_and_runs_on(self):
        for role in ROLES:
            with self.subTest(role):
                text = (ROOT / ".claude" / "agents" / f"{role}.md").read_text(encoding="utf-8")
                _, head, body = text.split("---\n", 2)
                for key in ("name", "description", "tools", "model"):
                    self.assertRegex(head, rf"(?m)^{key}: \S")
                self.assertIn(f"name: {role}\n", head)
                self.assertNotIn("model: inherit", head)
                for section in SECTIONS:
                    self.assertIn(section + "\n", body)

    def test_each_antigravity_role_file_points_at_the_same_instructions(self):
        for role in ROLES:
            with self.subTest(role):
                text = (ROOT / ".agents" / "agents" / f"{role}.md").read_text(encoding="utf-8")
                self.assertIn(f".claude/agents/{role}.md", text)

    def test_the_writers_request_names_a_role_file_that_exists(self):
        request = plan.writer_request({"title": "t", "id": "i", "niche": "n"}, ROOT / "shorts" / "story_99")
        named = re.findall(r"`([^`]*writer\.md)`", request)
        self.assertEqual(named, [".claude/agents/writer.md"])
        self.assertTrue((ROOT / named[0]).is_file())


if __name__ == "__main__":
    unittest.main()
