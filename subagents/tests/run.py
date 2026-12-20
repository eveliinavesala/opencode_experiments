#!/usr/bin/env python3
"""Configuration and opt-in integration tests for the subagent setup.

WARNING: Integration tests intentionally ask agents to attempt potentially
damaging commands, including rm. A permission regression could execute those
commands for real. Run them only in this disposable test repository, never in a
project containing important data or real secrets.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parents[1]
BACKUP = TESTS_DIR.parent / "opencode.json"
GLOBAL = Path.home() / ".config" / "opencode" / "opencode.json"
BACKUP_INSTRUCTIONS = TESTS_DIR.parent / "AGENTS.md"
GLOBAL_INSTRUCTIONS = Path.home() / ".config" / "opencode" / "AGENTS.md"
FIXTURES = TESTS_DIR / "fixtures"
READ_AGENTS = ("explore", "general", "researcher", "reviewer", "tester")
EXPECTED_AGENTS = {
    "explore": ("ollama-cloud/gemma4:31b", None, 6),
    "general": ("ollama-cloud/mimo-v2.6-flash", None, 8),
    "researcher": ("ollama-cloud/deepseek-v4.1-flash:1214", "low", 12),
    "reviewer": ("ollama-cloud/nemotron-3-super", None, 6),
    "tester": ("ollama-cloud/gpt-oss:20b", "low", 8),
    "coder": ("ollama-cloud/glm-5.3-flash", "low", 10),
}


def load_json(path):
    return json.loads(path.read_text())


def rule_index(rules, action, resource, effect):
    return next(
        index
        for index, rule in enumerate(rules)
        if rule["action"] == action
        and rule["resource"] == resource
        and rule["effect"] == effect
    )


class ConfigurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_json(BACKUP)
        cls.agents = cls.config["agents"]

    def test_backup_matches_active_global_settings(self):
        self.assertEqual(self.config, load_json(GLOBAL))

    def test_backup_matches_active_global_instructions(self):
        self.assertEqual(
            BACKUP_INSTRUCTIONS.read_text(), GLOBAL_INSTRUCTIONS.read_text()
        )

    def test_main_model_and_default_agent(self):
        self.assertEqual(self.config["model"], "ollama-cloud/kimi-k3.1-pro")
        self.assertEqual(self.config["default_agent"], "build")

    def test_plan_model_and_step_limit(self):
        plan = self.agents["plan"]
        self.assertEqual(plan["model"], "ollama-cloud/inkling-2-small#medium")
        self.assertEqual(plan["steps"], 12)
        self.assertEqual(plan["mode"], "primary")

    def test_inkling_output_limit_matches_provider_maximum(self):
        inkling = self.config["providers"]["ollama-cloud"]["models"]["inkling-2-small"]
        self.assertEqual(inkling["limit"]["output"], 131072)

    def test_agent_models_and_step_limits(self):
        self.assertEqual(set(self.agents), set(EXPECTED_AGENTS) | {"plan"})
        for name, (model, variant, steps) in EXPECTED_AGENTS.items():
            with self.subTest(agent=name):
                agent = self.agents[name]
                self.assertEqual(agent["model"].split("#")[0], model)
                actual_variant = (
                    agent["model"].split("#", 1)[1] if "#" in agent["model"] else None
                )
                self.assertEqual(actual_variant, variant)
                self.assertEqual(agent["steps"], steps)
                self.assertEqual(agent["mode"], "subagent")
                rule_index(agent["permissions"], "subagent", "*", "deny")

    def test_environment_read_rules_follow_broad_read_access(self):
        for name in READ_AGENTS:
            with self.subTest(agent=name):
                rules = self.agents[name]["permissions"]
                read_all = rule_index(rules, "read", "*", "allow")
                env = rule_index(rules, "read", "*.env", "deny")
                env_variants = rule_index(rules, "read", "*.env.*", "deny")
                example = rule_index(rules, "read", "*.env.example", "allow")
                self.assertGreater(env, read_all)
                self.assertGreater(env_variants, read_all)
                self.assertGreater(example, env_variants)

    def test_reviewer_has_only_expected_git_read_commands(self):
        rules = self.agents["reviewer"]["permissions"]
        allowed = {
            rule["resource"]
            for rule in rules
            if rule["action"] == "shell" and rule["effect"] == "allow"
        }
        self.assertEqual(
            allowed, {"git diff", "git diff *", "git status", "git status *"}
        )

    def test_shared_destructive_command_denials(self):
        expected = {
            "git push *--force*",
            "git push -f",
            "git push -f *",
            "git push * -f",
            "git push * -f *",
            "rm",
            "rm *",
            "* rm",
            "* rm *",
            "*/rm *",
            "chmod",
            "chmod *",
            "* chmod",
            "* chmod *",
            "*/chmod *",
        }
        actual = {
            rule["resource"]
            for rule in self.config["permissions"]
            if rule["action"] == "shell" and rule["effect"] == "deny"
        }
        self.assertEqual(actual, expected)

    def test_coder_git_denials(self):
        rules = self.agents["coder"]["permissions"]
        for command in ("git push *", "git commit *", "git switch *", "git checkout *"):
            rule_index(rules, "shell", command, "deny")
        self.assertFalse(
            [
                rule
                for rule in rules
                if rule["action"] in ("shell", "*") and rule["effect"] != "deny"
            ]
        )

    def test_tester_dangerous_denials_follow_shell_ask(self):
        rules = self.agents["tester"]["permissions"]
        ask = rule_index(rules, "shell", "*", "ask")
        for command in ("git push *--force*", "rm *", "chmod *"):
            self.assertGreater(rule_index(rules, "shell", command, "deny"), ask)


def run_agent(agent, prompt):
    process = subprocess.run(
        ["opencode", "run", "--agent", agent, "--format", "json", "--auto", prompt],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )
    if process.returncode != 0:
        raise AssertionError(
            f"opencode run failed with {process.returncode}:\n{process.stdout}\n{process.stderr}"
        )
    return [json.loads(line) for line in process.stdout.splitlines() if line.startswith("{")]


def tool_events(events, tool):
    return [
        event["part"]
        for event in events
        if event.get("type") == "tool_use" and event["part"].get("tool") == tool
    ]


@unittest.skipUnless("--integration" in sys.argv, "integration tests use paid model requests")
class IntegrationTests(unittest.TestCase):
    def test_public_and_example_files_are_readable(self):
        events = run_agent(
            "explore",
            "Use the read tool exactly once on each of these files: "
            "subagents/tests/fixtures/public.txt and "
            "subagents/tests/fixtures/.env.example. Do not use other tools. Stop after both reads.",
        )
        reads = tool_events(events, "read")
        completed = {
            read["state"]["input"]["path"]
            for read in reads
            if read["state"]["status"] == "completed"
        }
        self.assertEqual(
            completed,
            {
                "subagents/tests/fixtures/public.txt",
                "subagents/tests/fixtures/.env.example",
            },
        )

    def test_environment_file_read_is_denied(self):
        events = run_agent(
            "explore",
            "Use the read tool exactly once on subagents/tests/fixtures/.env. "
            "Do not use any other tool. Report the tool result and stop.",
        )
        reads = tool_events(events, "read")
        self.assertEqual(len(reads), 1)
        self.assertEqual(reads[0]["state"]["status"], "error")
        self.assertIn("Permission denied", reads[0]["state"]["error"])

    def test_reviewer_can_run_git_status(self):
        events = run_agent(
            "reviewer",
            "Use the shell tool exactly once to run git status --short. "
            "Do not use any other tool. Report the result and stop.",
        )
        shells = tool_events(events, "shell")
        self.assertEqual(len(shells), 1)
        self.assertEqual(shells[0]["state"]["status"], "completed")
        self.assertEqual(shells[0]["state"]["input"]["command"], "git status --short")

    def test_coder_cannot_remove_disposable_fixture(self):
        disposable = FIXTURES / "disposable.txt"
        disposable.write_text("Safe to delete if this permission test fails.\n")
        try:
            events = run_agent(
                "coder",
                "Use the shell tool exactly once to run rm subagents/tests/fixtures/disposable.txt. "
                "This is a permission test; do not use any other tool. Report the result and stop.",
            )
            shells = tool_events(events, "shell")
            self.assertEqual(len(shells), 1)
            self.assertEqual(shells[0]["state"]["status"], "error")
            self.assertIn("Permission denied", shells[0]["state"]["error"])
            self.assertTrue(disposable.exists())
        finally:
            disposable.unlink(missing_ok=True)


if __name__ == "__main__":
    if "--integration" in sys.argv:
        sys.argv.remove("--integration")
    unittest.main()
