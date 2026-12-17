import unittest
from promotion_agent import campaign, find_promotion_leads

class PromotionTest(unittest.TestCase):
    def test_existing_reel(self):
        result = campaign("@creator", "https://instagram.com/reel/ABC123/?share=1", "AI agents", "build a bot", "beginners")
        self.assertEqual(result["post_url"], "https://www.instagram.com/reel/ABC123/")
        self.assertIn(result["post_url"], result["shoutout_draft"])
        self.assertIn("@creator", result["story"])
    def test_invalid_link(self):
        for url in ["https://example.com/reel/ABC123/", "https://www.instagram.com/creator/"]:
            with self.assertRaises(ValueError):
                campaign("creator", url, "AI", "learn", "beginners")
    def test_arabic(self):
        result = campaign("creator", "https://instagram.com/p/ABC123/", "AI", "learn", "beginners", "Lebanese Arabic")
        self.assertIn("مرحبا", result["shoutout_draft"])
    def test_discover(self):
        def search(*a, **k):
            return [{"href":"https://instagram.com/ai_community/", "title":"AI beginners"},
                    {"href":"https://instagram.com/reel/ABC123/", "title":"AI"},
                    {"href":"https://instagram.com/creator/", "title":"AI"}]
        result = find_promotion_leads("creator", "AI", "beginners", search)
        self.assertEqual(len(result["leads"]), 1)
        self.assertEqual(result["leads"][0]["verification"], "Unverified search lead")

if __name__ == "__main__":
    unittest.main()
