import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_skill  # noqa: E402

GOOD_SKILL = "---\nname: {name}\ndescription: Does one useful thing.\n---\n\n# Demo\n\nPlugin version: {version}\n"
UI = "interface:\n  display_name: Demo\n  short_description: A demo skill.\n"


def make_skill(tmp, name="demo-skill", skill_text=None, version="0.1.0", extra=None):
    skill_dir = Path(tmp, name)
    (skill_dir / "agents").mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(skill_text or GOOD_SKILL.format(name=name, version=version))
    (skill_dir / "agents" / "ui_metadata.yaml").write_text(UI)
    for rel, content in (extra or {}).items():
        path = skill_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return skill_dir


def make_manifest(tmp, name="demo-skill", version="0.1.0", changelog=True):
    Path(tmp, "plugin.yaml").write_text(f"name: {name}\nversion: {version}\n")
    if changelog:
        Path(tmp, "CHANGELOG.md").write_text(f"# Changelog\n\n## {version} - 2026-12-28\n\n- First.\n")
    return Path(tmp, "plugin.yaml")


def codes(report):
    return sorted(message.split()[0] for message in report.errors)


class ValidatePackageTests(unittest.TestCase):
    def check(self, skill_dir, manifest=None, denylist=()):
        report = validate_skill.Report()
        text, _ = validate_skill.validate_package(
            validate_skill.files_from_dir(skill_dir), skill_dir.name, list(denylist), report
        )
        if manifest:
            validate_skill.validate_manifest(manifest, skill_dir.name, text, report)
        return report

    def test_good_skill_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = self.check(make_skill(tmp), make_manifest(tmp))
            self.assertTrue(report.ok, report.render())

    def test_uppercase_name_is_e3(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = GOOD_SKILL.format(name="Demo-Skill", version="0.1.0")
            self.assertEqual(codes(self.check(make_skill(tmp, skill_text=text))), ["E3"])

    def test_name_must_match_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = GOOD_SKILL.format(name="other-skill", version="0.1.0")
            self.assertEqual(codes(self.check(make_skill(tmp, skill_text=text))), ["E3"])

    def test_missing_front_matter_is_e2(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(codes(self.check(make_skill(tmp, skill_text="# Demo\n"))), ["E2"])

    def test_email_and_tenant_url_are_e5(self):
        with tempfile.TemporaryDirectory() as tmp:
            extra = {"references/notes.md": "Mail someone@contoso.com or see https://example." + "sharepoint.com/sites/Example"}
            self.assertEqual(codes(self.check(make_skill(tmp, extra=extra))), ["E5", "E5"])

    def test_denylisted_term_is_e5(self):
        with tempfile.TemporaryDirectory() as tmp:
            extra = {"references/notes.md": "Mentions Project Falcon here.\n"}
            report = self.check(make_skill(tmp, extra=extra), denylist=["project falcon"])
            self.assertEqual(codes(report), ["E5"])

    def test_junk_is_e6(self):
        with tempfile.TemporaryDirectory() as tmp:
            extra = {"scripts/__pycache__/x.cpython-312.pyc": "", "scripts/.DS_Store": ""}
            self.assertEqual(codes(self.check(make_skill(tmp, extra=extra))), ["E6", "E6"])

    def test_ui_metadata_needs_both_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = make_skill(tmp)
            (skill_dir / "agents" / "ui_metadata.yaml").write_text("interface:\n  display_name: Demo\n")
            self.assertEqual(codes(self.check(skill_dir)), ["E7"])

    def test_manifest_version_must_match_changelog_and_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = make_skill(tmp, version="0.1.0")
            manifest = make_manifest(tmp, version="0.2.0")
            self.assertEqual(codes(self.check(skill_dir, manifest)), ["E9"])
            Path(tmp, "CHANGELOG.md").write_text("# Changelog\n\n## 0.1.0\n")
            self.assertEqual(codes(self.check(skill_dir, manifest)), ["E8", "E9"])

    def test_bad_semver_is_e8(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = make_skill(tmp)
            manifest = make_manifest(tmp, version="1.0")
            self.assertEqual(codes(self.check(skill_dir, manifest)), ["E8"])

    def test_zip_with_nested_skill_md_is_e1(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp, "bad.zip")
            with zipfile.ZipFile(zip_path, "w") as archive:
                archive.writestr("demo-skill/SKILL.md", GOOD_SKILL.format(name="demo-skill", version="0.1.0"))
            report = validate_skill.Report()
            validate_skill.validate_package(validate_skill.files_from_zip(zip_path), None, [], report)
            self.assertEqual(codes(report), ["E1"])
            self.assertIn("zip the contents", report.errors[0])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = make_skill(tmp)
            manifest = make_manifest(tmp)
            self.assertEqual(validate_skill.main(["--skill", str(skill_dir), "--manifest", str(manifest)]), 0)
            (skill_dir / "SKILL.md").write_text("no front matter\n")
            self.assertEqual(validate_skill.main(["--skill", str(skill_dir)]), 1)


class FactorySkillTests(unittest.TestCase):
    def test_shipped_skill_is_valid(self):
        code = validate_skill.main(
            ["--skill", str(ROOT / "skills" / "copilot-plugin-dev"), "--manifest", str(ROOT / "plugin.yaml")]
        )
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
