import sys
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "evals"))
import build_skill_zip  # noqa: E402
import changelog_section  # noqa: E402
import render_registry  # noqa: E402
import run_evals  # noqa: E402
from manifest import read_flat, read_registry  # noqa: E402

SKILL = "---\nname: demo\ndescription: Demo.\n---\n\nPlugin version: 0.1.0\n"


class ManifestTests(unittest.TestCase):
    def test_read_flat_values_and_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "plugin.yaml")
            path.write_text('# manifest\nname: demo  # inline comment\nversion: "0.1.0"\n\nnote: a: b #tag\n')
            self.assertEqual(read_flat(path), {"name": "demo", "version": "0.1.0", "note": "a: b"})

    def test_read_flat_rejects_nesting(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "plugin.yaml")
            path.write_text("skills:\n  - a\n")
            with self.assertRaises(ValueError):
                read_flat(path)

    def test_quoted_values_preserve_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "plugins.yaml")
            path.write_text(
                'plugins:\n  - id: demo\n    notes: "Onboarded (PR #1)." # comment\n'
            )
            self.assertEqual(read_registry(path)["plugins"][0]["notes"], "Onboarded (PR #1).")
            path.write_text("notes: 'Onboarded (PR #2).' # comment\n")
            self.assertEqual(read_flat(path)["notes"], "Onboarded (PR #2).")

    def test_repo_registry_is_well_formed(self):
        registry = read_registry(ROOT / "plugins.yaml")
        ids = [plugin["id"] for plugin in registry["plugins"]]
        self.assertEqual(len(ids), len(set(ids)), "duplicate plugin ids")
        self.assertIn("copilot-plugin-dev", ids)
        for plugin in registry["plugins"]:
            for key in ("id", "display_name", "repo", "skill_dir", "status"):
                self.assertIn(key, plugin, f"{plugin.get('id')} is missing {key}")
            self.assertIn(plugin["status"], {"onboarded", "pending-onboarding", "planned"})

    def test_rendered_registry_is_committed(self):
        self.assertEqual(render_registry.main(["--check"]), 0)


class BuildZipTests(unittest.TestCase):
    def make_skill(self, tmp):
        skill = Path(tmp, "demo")
        (skill / "scripts" / "__pycache__").mkdir(parents=True)
        (skill / "SKILL.md").write_text(SKILL)
        (skill / "scripts" / "x.py").write_text("print('x')\n")
        (skill / "scripts" / "__pycache__" / "x.cpython-312.pyc").write_bytes(b"\x00")
        (skill / ".DS_Store").write_bytes(b"\x00")
        return skill

    def test_skill_md_at_root_and_junk_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_skill_zip.build(self.make_skill(tmp), Path(tmp, "dist", "demo.zip"))
            names = zipfile.ZipFile(out).namelist()
            self.assertEqual(names, ["SKILL.md", "scripts/x.py"])

    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_skill(tmp)
            first = build_skill_zip.build(skill, Path(tmp, "a.zip")).read_bytes()
            second = build_skill_zip.build(skill, Path(tmp, "b.zip")).read_bytes()
            self.assertEqual(first, second)

    def test_archive_named_from_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_skill(tmp)
            Path(tmp, "plugin.yaml").write_text("name: demo\nversion: 0.1.0\n")
            code = build_skill_zip.main(
                ["--skill", str(skill), "--manifest", str(Path(tmp, "plugin.yaml")), "--out-dir", str(Path(tmp, "dist"))]
            )
            self.assertEqual(code, 0)
            self.assertTrue(Path(tmp, "dist", "demo-0.1.0.zip").is_file())


class ChangelogTests(unittest.TestCase):
    TEXT = "# Changelog\n\n## 0.2.0 - 2026-12-30\n\n- Two.\n\n## [0.1.0] - 2026-12-28\n\n- One.\n- One more.\n"

    def test_section_extraction(self):
        self.assertEqual(changelog_section.section(self.TEXT, "0.2.0"), "- Two.")
        self.assertEqual(changelog_section.section(self.TEXT, "0.1.0"), "- One.\n- One more.")
        self.assertIsNone(changelog_section.section(self.TEXT, "9.9.9"))


class ReleaseWorkflowTests(unittest.TestCase):
    def test_release_notes_and_asset(self):
        workflow = (ROOT / ".github" / "workflows" / "plugin-release.yml").read_text()
        package_step = workflow.split("      - name: Validate and package\n", 1)[1]
        commands = package_step.split("        run: |\n", 1)[1].split("      - name:", 1)[0]
        commands = "\n".join(line[10:] for line in commands.splitlines())
        commands = commands.replace("${{ inputs.skill_dir }}", "skills/demo")
        commands = commands.replace("${{ inputs.manifest }}", "plugin.yaml")
        commands = commands.replace("${{ steps.meta.outputs.name }}", "demo")
        commands = commands.replace("${{ steps.meta.outputs.version }}", "0.1.0")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".factory").mkdir()
            (root / ".factory" / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)
            (root / "skills" / "demo").mkdir(parents=True)
            (root / "skills" / "demo" / "SKILL.md").write_text(SKILL)
            (root / "plugin.yaml").write_text("name: demo\nversion: 0.1.0\n")
            (root / "CHANGELOG.md").write_text("# Changelog\n\n## 0.1.0 - 2026-12-31\n\n- First.\n")
            subprocess.run(["bash", "-e", "-c", commands], cwd=root, check=True, capture_output=True, text=True)
            notes = (root / "dist" / "RELEASE_NOTES.md").read_text()
            self.assertTrue((root / "dist" / "demo-0.1.0.zip").is_file())
        self.assertIn("- First.", notes)
        self.assertNotIn("remove the existing", notes.lower())
        for step in ("Edit", "Upload and replace", "Instructions", "Plugin version:", "Update",
                     "confirmation", "refresh", "details page", "new chat", "demo what version are you?",
                     "Add", "Upload", "exactly one entry"):
            self.assertIn(step.lower(), notes.lower())
        self.assertIn('dist/${{ steps.meta.outputs.name }}-${{ steps.meta.outputs.version }}.zip', workflow)
        self.assertNotIn("dist/*.zip", workflow)


class RunEvalsTests(unittest.TestCase):
    def test_template_plugin_evals_pass(self):
        self.assertEqual(run_evals.main(["--plugin", str(ROOT / "templates" / "plugin")]), 0)

    def test_failing_script_eval_returns_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "evals").mkdir()
            Path(tmp, "evals", "bad.yaml").write_text(
                "name: bad\nkind: script\ncommand: python -c \"print('hello')\"\nexpect_contains: goodbye\n"
            )
            self.assertEqual(run_evals.main(["--plugin", tmp]), 1)


class PluginTemplateTests(unittest.TestCase):
    def test_manual_main_release_can_be_dispatched(self):
        workflow = (ROOT / "templates" / "plugin" / ".github" / "workflows" / "ci.yml").read_text()
        self.assertIn("  workflow_dispatch:\n", workflow)
        self.assertIn(
            "if: (github.event_name == 'push' || github.event_name == 'workflow_dispatch') "
            "&& github.ref == 'refs/heads/main'",
            workflow,
        )

    def test_skill_packages_versioned_change_notes(self):
        skill_dir = ROOT / "templates" / "plugin" / "skills" / "example-skill"
        skill_text = (skill_dir / "SKILL.md").read_text()
        notes_path = skill_dir / "references" / "changelog.md"
        notes = notes_path.read_text()
        version = next(
            line.partition(": ")[2]
            for line in skill_text.splitlines()
            if line.startswith("Plugin version: ")
        )
        packaged_files = {arcname for _, arcname in build_skill_zip.package_files(skill_dir)}
        self.assertIn("references/changelog.md", packaged_files)
        self.assertIn(f"## {version}", notes)
        self.assertIn("report only changes listed", skill_text)


if __name__ == "__main__":
    unittest.main()
