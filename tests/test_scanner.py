import unittest
from pathlib import Path
from py314_agent_compat.scanner import CompatibilityScanner
from py314_agent_compat.llm_adapter import OfflineFixtureAdapter

class TestCompatibilityScanner(unittest.TestCase):
    def setUp(self):
        self.fixture_dir = Path(__file__).parent / "fixtures" / "sample_agent_project"

    def test_scanner_finds_issues(self):
        scanner = CompatibilityScanner(str(self.fixture_dir))
        results = scanner.scan()
        
        self.assertEqual(results["status"], "FAIL")
        self.assertTrue(len(results["dependency_issues"]) > 0)
        self.assertTrue(len(results["code_issues"]) > 0)

    def test_offline_adapter(self):
        adapter = OfflineFixtureAdapter()
        patch = adapter.generate_migration_patch("greenlet")
        self.assertIn("greenlet", patch)

if __name__ == "__main__":
    unittest.main()
