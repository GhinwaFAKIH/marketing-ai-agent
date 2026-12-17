import unittest
from creator_agent import parse_insights, analyze, run_creator, discover_sources

class CreatorTests(unittest.TestCase):
    def test_missing_metrics_are_unknown(self):
        rows = parse_insights("title,reach,shares,follows\nA,200,4,\n")
        self.assertIsNone(rows[0]["follows"])
        self.assertIsNone(analyze(rows)["median_follow_rate"])
        self.assertEqual(analyze(rows)["median_share_rate"], 2)
    def test_ranking_by_follow_conversion(self):
        rows = parse_insights("title,reach,follows\nA,1000,10\nB,200,6\nTiny,20,3\n")
        self.assertEqual(analyze(rows)["top_reels"][0]["title"], "B")
        self.assertEqual(analyze(rows)["top_reels"][0]["follow_per_100_reached"], 3)
        self.assertNotIn("Tiny", [x["title"] for x in analyze(rows)["top_reels"]])
    def test_zero_reach(self):
        rows = parse_insights("title,reach,follows\nA,0,0\n")
        self.assertIsNone(analyze(rows)["scored_reels"][0]["follow_per_100_reached"])
    def test_invalid_inputs(self):
        for bad in ["title,reach\nA,-10\n", "title,reach\nA,nan\n", "title,reach\nA,1.5\n", "title,reach\n,5\n", "bad,reach\nA,2\n"]:
            with self.assertRaises(ValueError):
                parse_insights(bad)
    def test_no_insights(self):
        out = run_creator({"handle":"@example","niche":"AI education","language":"Lebanese Arabic","analytics":[]})
        self.assertEqual(len(out["calendar"]), 7)
        self.assertEqual(len(out["scripts"]), 4)
        self.assertIn("No actual",out["recommendations"][0])
        self.assertIsNone(out["baseline"]["follower_snapshot"])
        self.assertIn("No posts",out["review"])
    def test_use_insights(self):
        out = run_creator({"niche":"AI","analytics":parse_insights("title,reach,follows\nDemo,500,15\n")})
        self.assertIn("Demo",out["calendar"][5]["hook"])
    def test_research_filters(self):
        hits = [{"href":"https://example.org/official","title":"Official docs"},{"href":"https://example.org/official","title":"Duplicate"},{"href":"javascript:alert(1)"}]
        out = discover_sources("AI", search=lambda *a, **k: hits)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["url"], "https://example.org/official")
    def test_other_niche(self):
        out = run_creator({"niche":"Gardening", "analytics":[]})
        self.assertIn("Gardening",out["calendar"][0]["hook"])

if __name__ == "__main__":
    unittest.main()
