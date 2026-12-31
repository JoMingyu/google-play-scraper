import json
from unittest import TestCase
from unittest.mock import patch

from google_play_scraper import app, permissions, reviews, reviews_all, search
from google_play_scraper.exceptions import NotFoundError, ReviewPageError


class SearchTests(TestCase):
    def run_search(self, sections, n_hits=2):
        data = json.dumps([[None, sections]])
        html = (
            "AF_initDataCallback({key: 'ds:4', data:"
            + data
            + ", sideChannel: {}});</script>"
        )
        with patch("google_play_scraper.features.search.get", return_value=html):
            return search("example", n_hits=n_hits)

    def test_empty_and_null_sections(self):
        self.assertEqual(self.run_search([[None] * 24]), [])

    def test_null_promoted_result_keeps_regular_results(self):
        section = [None] * 24
        section[22] = [[[[["com.example.first"], None, None, "Example"]]]]

        rows = self.run_search([section])

        self.assertEqual(
            [(row["appId"], row["title"]) for row in rows],
            [("com.example.first", "Example")],
        )

    def test_featured_result_counts_toward_limit(self):
        featured_card = [None] * 11 + [[["org.example.featured"]]]
        featured_section = [None] * 23 + [[None] * 16 + [featured_card]]
        regular_cards = [
            [[[app_id]]] for app_id in ("org.example.one", "org.example.two")
        ]
        regular_section = [None] * 22 + [[regular_cards]]
        sections = [featured_section, regular_section]

        for n_hits, expected in (
            (2, ["org.example.featured", "org.example.one"]),
            (3, ["org.example.featured", "org.example.one", "org.example.two"]),
        ):
            with self.subTest(n_hits=n_hits):
                rows = self.run_search(sections, n_hits=n_hits)
                self.assertEqual([row["appId"] for row in rows], expected)

    def test_featured_card_after_empty_section(self):
        details = [None] * 42
        details[0] = ["Example"]
        details[41] = [[None, None, "/store/apps/details?id=org.example"]]
        featured = [None] * 23 + [[None] * 16 + [[None, None, details]]]
        rows = self.run_search([[None] * 24, featured])
        self.assertEqual(
            [(r["appId"], r["title"]) for r in rows], [("org.example", "Example")]
        )


class ReviewTests(TestCase):
    @patch("google_play_scraper.features.reviews._fetch_review_items")
    def test_first_page_failure(self, fetch):
        fetch.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            reviews("example", timeout=2)
        self.assertEqual(fetch.call_args[1]["timeout"], 2)

    @patch("google_play_scraper.features.reviews._fetch_review_items")
    def test_partial_page_can_resume(self, fetch):
        fetch.side_effect = [([["review-1"]], "next"), TimeoutError(), ([], None)]
        with self.assertRaises(ReviewPageError) as raised:
            reviews_all("example")
        error = raised.exception
        self.assertEqual([r["reviewId"] for r in error.reviews], ["review-1"])
        self.assertEqual(error.continuation_token.token, "next")
        rows, end = reviews("example", continuation_token=error.continuation_token)
        self.assertEqual(rows, [])
        self.assertIsNone(end.token)


class SparseAppDetailsTests(TestCase):
    def run_app(self, details):
        html = (
            "AF_initDataCallback({key: 'ds:5', data:"
            + json.dumps([None, [None, None, details]])
            + ", sideChannel: {}});</script>"
        )
        with patch("google_play_scraper.features.app.get", return_value=html):
            return app("example")

    def test_trailing_fields_in_dict(self):
        details = [None] * 103 + [
            {
                "141": [[["3.4.8"]]],
                "146": [["Sep 12, 2025", [1757634222, 565000000]]],
            }
        ]
        details[79] = [[["Books & Reference", None, "BOOKS_AND_REFERENCE"]]]

        result = self.run_app(details)

        self.assertEqual(result["version"], "3.4.8")
        self.assertEqual(result["updated"], 1757634222)
        self.assertEqual(result["lastUpdatedOn"], "Sep 12, 2025")
        self.assertEqual(
            result["categories"],
            [{"name": "Books & Reference", "id": "BOOKS_AND_REFERENCE"}],
        )

    def test_missing_version_keeps_fallback(self):
        for details in ([None] * 140 + [[[None, []]]], [None] * 103 + [{"146": []}]):
            with self.subTest(length=len(details)):
                result = self.run_app(details)
                self.assertEqual(result["version"], "Varies with device")


class RequestTimeoutTests(TestCase):
    def test_get_lookups_keep_override_on_fallback(self):
        for endpoint in ("app", "search"):
            lookup = {"app": app, "search": search}[endpoint]
            with self.subTest(endpoint=endpoint), patch(
                "google_play_scraper.features.{}.get".format(endpoint),
                side_effect=[NotFoundError(), ""],
            ) as get:
                lookup("example", timeout=2.5)
                self.assertEqual(
                    [call[1]["timeout"] for call in get.call_args_list], [2.5, 2.5]
                )

    @patch("google_play_scraper.features.permissions.post")
    def test_permissions_forwards_override(self, post):
        post.return_value = ")]}'\n\n" + json.dumps([[None, None, "[]"]])
        self.assertEqual(permissions("example", timeout=2.5), {})
        self.assertEqual(post.call_args[1]["timeout"], 2.5)

    @patch("google_play_scraper.features.reviews.post")
    def test_reviews_all_forwards_override_to_every_page(self, post):
        first = json.dumps([[["review-1"]], [None, "next"]])
        post.side_effect = [
            ")]}'\n\n" + json.dumps([[None, None, payload]])
            for payload in (first, "[]")
        ]
        self.assertEqual(
            [row["reviewId"] for row in reviews_all("example", timeout=2.5)],
            ["review-1"],
        )
        self.assertEqual(
            [call[1]["timeout"] for call in post.call_args_list], [2.5, 2.5]
        )
