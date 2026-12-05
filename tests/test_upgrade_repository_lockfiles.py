from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.pipeline.upgrade_repository_lockfiles import (  # noqa: E402
    direct_npm_packages,
    rewrite_engine_spec,
    rewrite_instruction_text,
    rewrite_nvmrc,
    upgrade_repository_lockfiles,
)


LTS = (26, "26.14.0")


class LockfileUpgradeTests(unittest.TestCase):
    def test_node_pin_rewrites_single_major_specs(self) -> None:
        self.assertEqual(rewrite_nvmrc("24\n", *LTS), "26\n")
        self.assertEqual(rewrite_nvmrc("22.16.0\n", *LTS), "26.14.0\n")
        self.assertIsNone(rewrite_nvmrc("26\n", *LTS))
        self.assertEqual(rewrite_engine_spec("24.x", *LTS), "26.x")
        self.assertEqual(rewrite_engine_spec("24.18.x", *LTS), "26.14.x")
        self.assertEqual(rewrite_engine_spec(">=24 <25", *LTS), ">=26 <27")
        self.assertIsNone(rewrite_engine_spec(">=22.20.0", *LTS))
        self.assertIsNone(rewrite_engine_spec(">=22.22.2 <23 || >=24.0.0 <27", *LTS))

    def test_instruction_lines_follow_the_bumped_major(self) -> None:
        text = "Node.js 24 (see `.nvmrc`; engines `>=24 <25`).\nUse Node 24.18.x here.\nLeave build 24 alone.\n"
        updated = rewrite_instruction_text(text, {24}, *LTS)
        self.assertIn("Node.js 26", updated)
        self.assertIn(">=26 <27", updated)
        self.assertIn("Node 26.14.x", updated)
        self.assertIn("Leave build 24 alone.", updated)

    def test_npm_command_requests_latest_registry_packages(self) -> None:
        packages = direct_npm_packages(
            {
                "dependencies": {"react": "19.2.7", "local": "file:../pkg", "linked": "workspace:*"},
                "devDependencies": {"vitest": "^4.0.0"},
            }
        )
        self.assertEqual(packages, ["react", "vitest"])

    def test_preview_plans_pins_and_lock_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "sample"
            (repo / ".cursor" / "skills" / "demo").mkdir(parents=True)
            (repo / "node_modules" / "left-alone").mkdir(parents=True)
            (repo / ".nvmrc").write_text("24\n", encoding="utf-8")
            (repo / "package.json").write_text(
                json.dumps({"engines": {"node": "24.x"}, "dependencies": {"left": "1.0.0"}}),
                encoding="utf-8",
            )
            (repo / "package-lock.json").write_text("{}\n", encoding="utf-8")
            (repo / "AGENTS.md").write_text("Use Node.js 24.\n", encoding="utf-8")
            (repo / ".cursor" / "skills" / "demo" / "SKILL.md").write_text("Node.js 24 runtime.\n", encoding="utf-8")
            (repo / "node_modules" / "left-alone" / "package-lock.json").write_text("{}\n", encoding="utf-8")
            (root / "repositories.toml").write_text(
                "[[repositories]]\nid = 'sample'\npath = '"
                + str(repo).replace("\\", "\\\\")
                + "'\nenabled = true\nscope = 'local'\nrisk_tags = []\n",
                encoding="utf-8",
            )
            (root / "config.toml").write_text("allow_other_repository_writes = true\n", encoding="utf-8")
            calls: list[list[str]] = []

            result = upgrade_repository_lockfiles(
                repositories_path=root / "repositories.toml",
                reports_dir=root / "reports",
                config_path=root / "config.toml",
                apply=False,
                confirm_repo_write=False,
                node_lts=LTS,
                runner=lambda command, cwd: calls.append(command) or (0, ""),
                progress_live=False,
            )

            self.assertEqual(calls, [])
            self.assertEqual((repo / ".nvmrc").read_text(encoding="utf-8"), "24\n")
            self.assertIn("Node.js 24", (repo / "AGENTS.md").read_text(encoding="utf-8"))
            labels = {item["label"] for item in result["results"]}
            self.assertIn(".nvmrc", labels)
            self.assertIn("package-lock.json", labels)
            self.assertIn(".cursor/skills/demo/SKILL.md", labels)
            self.assertNotIn("node_modules/left-alone/package-lock.json", labels)

    def test_apply_writes_pins_and_runs_the_lock_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "sample"
            repo.mkdir()
            (repo / ".nvmrc").write_text("24\n", encoding="utf-8")
            (repo / "package.json").write_text(
                json.dumps({"engines": {"node": ">=24 <25"}, "dependencies": {"left": "1.2.3"}}),
                encoding="utf-8",
            )
            (repo / "package-lock.json").write_text("{}\n", encoding="utf-8")
            (repo / "uv.lock").write_text("version = 1\n", encoding="utf-8")
            (repo / "README.md").write_text("Requirements: Node.js 24 (see `.nvmrc`).\n", encoding="utf-8")
            owned = "[[repositories]]\nid = 'sample'\npath = '%s'\nenabled = true\nscope = 'local'\nrisk_tags = []\n" % str(repo).replace("\\", "\\\\")
            reference = root / "upstream"
            reference.mkdir()
            (reference / "package-lock.json").write_text("{}\n", encoding="utf-8")
            (reference / "AGENTS.md").write_text("Node.js 24\n", encoding="utf-8")
            third = "[[repositories]]\nid = 'upstream'\npath = '%s'\nenabled = true\nscope = 'third_party_reference'\nrisk_tags = ['not_owned', 'third_party', 'read_only_reference']\n" % str(reference).replace("\\", "\\\\")
            (root / "repositories.toml").write_text(owned + third, encoding="utf-8")
            (root / "config.toml").write_text("allow_other_repository_writes = true\n", encoding="utf-8")
            calls: list[tuple[list[str], Path]] = []

            def runner(command: list[str], cwd: Path) -> tuple[int, str]:
                calls.append((command, cwd))
                return 0, ""

            result = upgrade_repository_lockfiles(
                repositories_path=root / "repositories.toml",
                reports_dir=root / "reports",
                config_path=root / "config.toml",
                apply=True,
                confirm_repo_write=True,
                node_lts=LTS,
                runner=runner,
                tool=lambda name: name,
                progress_live=False,
            )

            self.assertEqual((repo / ".nvmrc").read_text(encoding="utf-8"), "26\n")
            package_json = json.loads((repo / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(package_json["engines"]["node"], ">=26 <27")
            self.assertIn("Node.js 26", (repo / "README.md").read_text(encoding="utf-8"))
            self.assertEqual((reference / "AGENTS.md").read_text(encoding="utf-8"), "Node.js 24\n")
            npm_calls = [command for command, _cwd in calls if command[0] == "npm"]
            uv_calls = [command for command, _cwd in calls if command[0] == "uv"]
            self.assertEqual(npm_calls, [["npm", "install", "--ignore-scripts", "--package-lock-only", "--no-audit", "--no-fund", "left@latest"]])
            self.assertEqual(uv_calls, [["uv", "lock", "--upgrade"]])
            self.assertEqual(result["failed"], 0)
            self.assertTrue(any(item["id"] == "upstream" and item["status"] == "skipped" for item in result["results"]))

    def test_apply_requires_confirmation_and_config_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "repositories.toml").write_text("", encoding="utf-8")
            (root / "closed.toml").write_text("allow_other_repository_writes = false\n", encoding="utf-8")
            (root / "open.toml").write_text("allow_other_repository_writes = true\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                upgrade_repository_lockfiles(
                    repositories_path=root / "repositories.toml",
                    reports_dir=root / "reports",
                    config_path=root / "open.toml",
                    apply=True,
                    confirm_repo_write=False,
                    node_lts=LTS,
                    progress_live=False,
                )
            with self.assertRaises(RuntimeError):
                upgrade_repository_lockfiles(
                    repositories_path=root / "repositories.toml",
                    reports_dir=root / "reports",
                    config_path=root / "closed.toml",
                    apply=True,
                    confirm_repo_write=True,
                    node_lts=LTS,
                    progress_live=False,
                )

    def test_failed_lock_command_is_deferred_and_strict_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "sample"
            repo.mkdir()
            (repo / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
            (repo / "uv.lock").write_text("version = 1\n", encoding="utf-8")
            (root / "repositories.toml").write_text(
                "[[repositories]]\nid = 'sample'\npath = '"
                + str(repo).replace("\\", "\\\\")
                + "'\nenabled = true\nscope = 'local'\nrisk_tags = []\n",
                encoding="utf-8",
            )
            (root / "config.toml").write_text("allow_other_repository_writes = true\n", encoding="utf-8")

            result = upgrade_repository_lockfiles(
                repositories_path=root / "repositories.toml",
                reports_dir=root / "reports",
                config_path=root / "config.toml",
                apply=True,
                confirm_repo_write=True,
                strict=True,
                node_lts=LTS,
                runner=lambda command, cwd: (1, "resolver failed"),
                tool=lambda name: name,
                progress_live=False,
            )

            self.assertEqual(result["failed"], 1)
            self.assertTrue(result["strict_failure"])
            self.assertEqual(result["results"][0]["reason"], "resolver failed")


if __name__ == "__main__":
    unittest.main()
