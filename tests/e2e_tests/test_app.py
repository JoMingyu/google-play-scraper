from unittest import TestCase

from google_play_scraper.features.app import app


class TestApp(TestCase):
    def test_e2e_scenario_1(self):
        result = app("air.com.Tatsuki.CookieBreaker")

        self.assertEqual("Cookie Breaker!!!", result["title"])
        self.assertEqual("air.com.Tatsuki.CookieBreaker", result["appId"])
        self.assertEqual(
            "https://play.google.com/store/apps/details?id=air.com.Tatsuki.CookieBreaker&hl=en&gl=us",
            result["url"],
        )
        self.assertTrue(
            result["description"].startswith(
                "Cookie Breaker!!! Is an exhilarating game where you demolish cookies with heavy fire power. \r\n\r\nG"
            )
        )
        self.assertTrue(
            result["descriptionHTML"].startswith(
                "Cookie Breaker!!! Is an exhilarating game where you demolish cookies with heavy fire power. <br><br>G"
            )
        )
        self.assertEqual(
            "If you baked too many cookies…\nDestroy a bunch of them using fire power!",
            result["summary"],
        )
        self.assertEqual("100,000+", result["installs"])
        self.assertEqual(100000, result["minInstalls"])
        self.assertTrue(1 <= result["score"] <= 5)
        self.assertTrue(9500 <= result["ratings"])
        self.assertTrue(200 <= result["reviews"])
        self.assertTrue(result["reviews"] < result["ratings"])
        self.assertEqual(len(result["histogram"]), 5)
        self.assertTrue(all(n >= 0 for n in result["histogram"]))
        self.assertGreater(sum(result["histogram"]), 0)
        self.assertEqual(0, result["price"])
        self.assertTrue(result["free"])
        self.assertEqual("USD", result["currency"])
        self.assertTrue(result["offersIAP"])
        self.assertEqual("$0.99 - $2.99 per item", result["inAppProductPrice"])
        # self.assertEqual("Varies", result["androidVersion"])
        # self.assertEqual("Varies with device", result["androidVersionText"])
        self.assertEqual("Tatsuki", result["developer"])
        self.assertEqual("Tatsuki", result["developerId"])
        self.assertEqual("sskttk.android@gmail.com", result["developerEmail"])
        self.assertEqual("https://sskttk-app.com/", result["developerWebsite"])
        self.assertTrue(result["developerAddress"])
        self.assertEqual("https://sskttk-app.com/?page_id=223", result["privacyPolicy"])
        # self.assertEqual("8524055825995721370", result["developerInternalID"])
        self.assertEqual("Simulation", result["genre"])
        self.assertEqual("GAME_SIMULATION", result["genreId"])
        self.assertTrue(result["categories"])
        self.assertGreaterEqual(len(result["categories"]), 1)
        self.assertEqual("Simulation", result["categories"][0]["name"])
        self.assertEqual("GAME_SIMULATION", result["categories"][0]["id"])
        self.assertTrue(result["icon"].startswith("https://"))
        self.assertTrue(result["headerImage"].startswith("https://"))
        self.assertTrue(result["screenshots"])
        for screenshot_url in result["screenshots"]:
            self.assertTrue(
                screenshot_url.startswith("https://play-lh.googleusercontent.com/")
            )

        self.assertIsNone(result["video"])
        self.assertIsNone(result["videoImage"])
        self.assertEqual("Everyone 10+", result["contentRating"])
        self.assertEqual("Fantasy Violence", result["contentRatingDescription"])
        self.assertTrue(result["adSupported"])
        self.assertTrue(result["containsAds"])
        self.assertEqual("Jan 7, 2014", result["released"])
        self.assertGreater(result["updated"], 0)
        self.assertTrue(result["version"])
        self.assertFalse(result["comments"])
        # self.assertTrue(result["similarApps"])
        # self.assertTrue(result["moreByDeveloper"])

    def test_e2e_scenario_2(self):
        """
        Testing for privacyPolicy, false value of adSupported, containsAds, offersIAP
        that excluded from scenario 1
        """
        res = app("com.google.android.calendar")

        self.assertEqual("http://www.google.com/policies/privacy", res["privacyPolicy"])
        self.assertFalse(res["adSupported"])
        self.assertFalse(res["containsAds"])
        self.assertFalse(res["offersIAP"])

    def test_e2e_scenario_3(self):
        """
        Testing for video, videoImage that excluded from scenario 1~2
        """
        res = app("com.sgn.pandapop.gp")

        self.assertTrue(res["video"].startswith("https://www.youtube.com/embed/"))
        self.assertTrue(res["videoImage"].startswith("https://"))

    def test_e2e_scenario_4(self):
        """
        Testing for free, price that excluded from scenario 1~4
        """
        res = app("com.simplemobiletools.gallery.pro")

        self.assertFalse(res["free"])
        self.assertEqual(2.99, res["price"])

        # TODO free app / non free app 구분

    def test_e2e_scenario_5(self):
        """
        Testing for free, offersIAP, inAppProductPrice of free app
        """

        res = app("com.nhn.android.search")

        self.assertTrue(res["free"])
        self.assertFalse(res["offersIAP"])
        self.assertFalse(res["inAppProductPrice"])

        # TODO IAP, inAppProductPrice가 유효한 값인 경우에 대한 테스트
