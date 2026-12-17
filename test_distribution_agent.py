import unittest
from urllib.parse import urlparse, parse_qs
from distribution_agent import distribution_pack

class DistributionTest(unittest.TestCase):
    def test_pack(self):
        p = distribution_pack("creator", "https://instagram.com/reel/ABC123/?share=yes", "AI agents", "build a bot", "beginners", "AI, Telegram, AI")
        self.assertEqual(p["destination"], "https://www.instagram.com/reel/ABC123/")
        self.assertEqual(p["keywords"], ["AI", "Telegram"])
        self.assertEqual(p["pinterest"]["destination_url"], p["destination"])
        self.assertIn(p["destination"], p["linkedin"])
        self.assertEqual(parse_qs(urlparse(p["linkedin_share_url"]).query)["url"], [p["destination"]])
        self.assertIn("@creator", p["instagram_caption"])
    def test_bad_url(self):
        for url in ("https://instagram.com/creator/", "https://evil.test/reel/ABC123/"):
            with self.assertRaises(ValueError):
                distribution_pack("creator", url, "topic", "benefit", "audience")
    def test_blank(self):
        with self.assertRaises(ValueError):
            distribution_pack("creator", "https://instagram.com/reel/ABC123/", "topic", "", "audience")

if __name__ == "__main__":
    unittest.main()
