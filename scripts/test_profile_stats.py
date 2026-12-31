"""The profile source must not publish the removed GitHub stats cards."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent


class ProfileStatsTests(unittest.TestCase):
    def test_profile_source_has_no_stats_section(self):
        profile = (ROOT / "profile/README.profile.md").read_text()
        self.assertNotIn("Statistik GitHub", profile)
        self.assertNotIn("github-readme-stats", profile)
        self.assertNotIn("Statistik GitHub Candra261105", profile)
        self.assertNotIn("Bahasa teratas Candra261105", profile)

    def test_profile_source_keeps_other_sections(self):
        profile = (ROOT / "profile/README.profile.md").read_text()
        self.assertIn("github-contribution-grid-snake", profile)
        self.assertIn("## OpenCode Toolkit", profile)
        self.assertIn("## Featured projects", profile)


if __name__ == "__main__":
    unittest.main()
