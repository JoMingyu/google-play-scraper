from unittest import TestCase

from google_play_scraper.features.permissions import permissions


class TestPermission(TestCase):
    def test_reply_data_all_types(self):
        result = permissions("com.spotify.music", lang="en", country="us")

        self.assertIn("Other", result)
        self.assertGreater(len(result), 1)
        for group, items in result.items():
            self.assertIsInstance(group, str)
            self.assertTrue(items)
            self.assertEqual(sorted(items), items)

    def test_reply_data_only_other_type(self):
        result = permissions("example.matharithmetics", lang="en", country="us")
        self.assertIn("full network access", result["Other"])
