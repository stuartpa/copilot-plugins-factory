import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExampleTests(unittest.TestCase):
    def test_skill_md_exists(self):
        self.assertTrue((ROOT / "skills" / "example-skill" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
