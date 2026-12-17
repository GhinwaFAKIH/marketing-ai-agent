import tempfile
import unittest
from datetime import date
from pathlib import Path
from growth_agent import (instagram_link, discover, draft_collaboration,
                          GrowthStore, action_plan)

class GrowthTests(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(instagram_link("https://instagram.com/Ai.Creator/?x=1"),
                         ("profile", "https://www.instagram.com/ai.creator/"))
        for bad in ("http://instagram.com/test/", "https://instagram.com.evil.test/test/",
                    "https://user@instagram.com/test/", "https://instagram.com/accounts/",
                    "https://instagram.com/reels/", "https://instagram.com:444/test/"):
            self.assertIsNone(instagram_link(bad))
        self.assertEqual(instagram_link("https://www.instagram.com/reel/ABC_def-01/?foo=bar")[0], "post")

    def test_discovery(self):
        def fake(q, max_results):
            return [{"href":"https://instagram.com/own/", "title":"AI agents"},
                    {"href":"https://instagram.com/creator/?x=1", "title":"AI agents tutorial", "body":"education for beginners"},
                    {"href":"https://instagram.com/creator/", "title":"AI"},
                    {"href":"https://instagram.com/reel/Abcdef123/", "title":"AI tutorial"},
                    {"href":"https://instagram.com/irrelevant/", "title":"cakes"},
                    {"href":"https://example.com", "title":"AI agents"}]
        result = discover("own", "AI agents education", "beginners", fake)
        self.assertEqual(len(result["leads"]), 2)
        self.assertEqual(result["leads"][0]["url"], "https://www.instagram.com/creator/")
        self.assertEqual(result["leads"][0]["score"], 4)
        self.assertEqual(result["leads"][0]["verification"], "Unverified search lead")

    def test_search_failure(self):
        def fail(*a, **k):
            raise RuntimeError()
        result = discover("own", "AI", "beginners", fail)
        self.assertEqual(result["leads"], [])
        self.assertEqual(len(result["warnings"]), 3)

    def test_draft_requires_reviewed_detail(self):
        with self.assertRaises(ValueError):
            draft_collaboration("own", "Creator", "", "joint reel")
        draft = draft_collaboration("own", "Creator", "local AI tutorials", "comparison Reel")
        self.assertIn("local AI tutorials", draft)
        self.assertIn("@own", draft)
        self.assertIn("comparison Reel", draft)
        self.assertIn("مرحبا", draft_collaboration("own", "Creator", "AI", "Reel", "Lebanese Arabic"))

    def test_store(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "local.sqlite3"
            db = GrowthStore(path)
            db.save_lead("one", "https://instagram.com/creator/", "Creator")
            db.save_lead("one", "https://instagram.com/creator/?x=1", "Creator", "verified", "Contacted manually")
            self.assertEqual(len(GrowthStore(path).leads("one")), 1)
            self.assertEqual(db.leads("one")[0]["status"], "Contacted manually")
            self.assertEqual(db.leads("two"), [])
            self.assertEqual(db.leads("one")[0]["observation"], "verified")
            with self.assertRaises(ValueError):
                db.save_lead("one", "https://example.com", "Not Instagram")

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            db = GrowthStore(Path(folder) / "db")
            db.snapshot("own", "2020-01-01", 10)
            db.snapshot("own", "2020-01-02", 8)
            db.snapshot("own", "2020-01-02", 12)
            self.assertEqual(db.history("own")[-1]["net_change"], 2)
            self.assertIsNone(db.history("own")[0]["net_change"])
            self.assertEqual(db.history("other"), [])
            for invalid in [-1, 1.5, True]:
                with self.assertRaises(ValueError):
                    db.snapshot("own", date.today(), invalid)

    def test_action_plan(self):
        self.assertEqual(action_plan("AI", "beginners", [1,2])[0]["target"], 2)
        self.assertEqual(action_plan("AI", "beginners", [])[0]["target"], 0)

if __name__ == "__main__":
    unittest.main()
