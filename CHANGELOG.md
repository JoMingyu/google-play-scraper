# Changelog

## 1.4.0

- Added a per-call `timeout` keyword to `app()`, `search()`, and `permissions()`. `reviews()` continues to accept it, and `reviews_all()` now exposes it in its signature. The default is 30 seconds per blocking socket operation. The override also applies to fallback requests and subsequent review pages. Thanks to @ddxv for the original proposal in [#228](https://github.com/JoMingyu/google-play-scraper/pull/228).
- Added search regression tests for responses with an empty featured slot and for result limits when a featured app is present. Thanks to @gennamon and @Lalit899 for [#253](https://github.com/JoMingyu/google-play-scraper/pull/253) and [#236](https://github.com/JoMingyu/google-play-scraper/pull/236).
- Updated CI to test Python 3.9 through 3.15 and run live Google Play checks separately. The minimum installation version remains Python 3.7. See [#255](https://github.com/JoMingyu/google-play-scraper/pull/255).

## 1.3.0 and earlier

See the [GitHub release history](https://github.com/JoMingyu/google-play-scraper/releases).
