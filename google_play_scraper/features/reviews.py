import json
from time import sleep
from typing import List, Optional, Tuple

from google_play_scraper import Sort
from google_play_scraper.constants.element import ElementSpecs
from google_play_scraper.constants.regex import Regex
from google_play_scraper.constants.request import Formats
from google_play_scraper.exceptions import GooglePlayScraperException, ReviewPageError
from google_play_scraper.utils.request import DEFAULT_TIMEOUT, post

MAX_COUNT_EACH_FETCH = 4500


class _ContinuationToken:
    __slots__ = (
        "token",
        "lang",
        "country",
        "sort",
        "count",
        "filter_score_with",
        "filter_device_with",
    )

    def __init__(
        self, token, lang, country, sort, count, filter_score_with, filter_device_with
    ):
        self.token = token
        self.lang = lang
        self.country = country
        self.sort = sort
        self.count = count
        self.filter_score_with = filter_score_with
        self.filter_device_with = filter_device_with


def _fetch_review_items(
    url: str,
    app_id: str,
    sort: int,
    count: int,
    filter_score_with: Optional[int],
    filter_device_with: Optional[int],
    pagination_token: Optional[str],
    timeout=DEFAULT_TIMEOUT,
):
    dom = post(
        url,
        Formats.Reviews.build_body(
            app_id,
            sort,
            count,
            "null" if filter_score_with is None else filter_score_with,
            "null" if filter_device_with is None else filter_device_with,
            pagination_token,
        ),
        {"content-type": "application/x-www-form-urlencoded"},
        timeout=timeout,
    )
    match = json.loads(Regex.REVIEWS.findall(dom)[0])
    frame = match[0]
    if frame[2] is None:
        if pagination_token and len(frame) > 5 and frame[5] == [3]:
            return [], None
        raise GooglePlayScraperException("Missing review response")
    page = json.loads(frame[2])
    if not page or not page[0]:
        return [], None
    cursor = page[1] if len(page) > 1 else None
    token = cursor[-1] if cursor else None
    return page[0], token if isinstance(token, str) and token else None


def reviews(
    app_id: str,
    lang: str = "en",
    country: str = "us",
    sort: Sort = Sort.NEWEST,
    count: int = 100,
    filter_score_with: int = None,
    filter_device_with: int = None,
    continuation_token: _ContinuationToken = None,
    timeout: Optional[float] = DEFAULT_TIMEOUT,
) -> Tuple[List[dict], _ContinuationToken]:
    sort = sort.value

    if continuation_token is not None:
        token = continuation_token.token

        if token is None:
            return (
                [],
                continuation_token,
            )

        lang = continuation_token.lang
        country = continuation_token.country
        sort = continuation_token.sort
        count = continuation_token.count
        filter_score_with = continuation_token.filter_score_with
        filter_device_with = continuation_token.filter_device_with
    else:
        token = None

    url = Formats.Reviews.build(lang=lang, country=country)

    _fetch_count = count

    result = []

    while True:
        if _fetch_count <= 0:
            break

        if _fetch_count > MAX_COUNT_EACH_FETCH:
            _fetch_count = MAX_COUNT_EACH_FETCH

        try:
            review_items, next_token = _fetch_review_items(
                url,
                app_id,
                sort,
                _fetch_count,
                filter_score_with,
                filter_device_with,
                token,
                timeout=timeout,
            )
            if next_token is not None and next_token == token:
                raise GooglePlayScraperException("Google Play repeated a review cursor")
        except Exception as exc:
            if not result:
                raise
            cursor = _ContinuationToken(
                token, lang, country, sort, count, filter_score_with, filter_device_with
            )
            raise ReviewPageError(result, cursor) from exc

        token = next_token

        for review in review_items:
            result.append(
                {
                    k: spec.extract_content(review)
                    for k, spec in ElementSpecs.Review.items()
                }
            )

        _fetch_count = count - len(result)

        if token is None:
            break

    return (
        result,
        _ContinuationToken(
            token, lang, country, sort, count, filter_score_with, filter_device_with
        ),
    )


def reviews_all(
    app_id: str,
    sleep_milliseconds: int = 0,
    *,
    timeout: Optional[float] = DEFAULT_TIMEOUT,
    **kwargs
) -> list:
    kwargs.pop("count", None)
    kwargs.pop("continuation_token", None)

    continuation_token = None

    result = []

    while True:
        try:
            _result, continuation_token = reviews(
                app_id,
                count=MAX_COUNT_EACH_FETCH,
                continuation_token=continuation_token,
                timeout=timeout,
                **kwargs
            )
        except ReviewPageError as exc:
            raise ReviewPageError(result + exc.reviews, exc.continuation_token) from exc
        except Exception as exc:
            if not result:
                raise
            raise ReviewPageError(result, continuation_token) from exc

        result += _result

        if continuation_token.token is None:
            break

        if sleep_milliseconds:
            sleep(sleep_milliseconds / 1000)

    return result
