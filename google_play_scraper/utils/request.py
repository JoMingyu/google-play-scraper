import time
from typing import Union
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from google_play_scraper.exceptions import ExtraHTTPError, NotFoundError

DEFAULT_TIMEOUT = 30

MAX_RETRIES = 3
RATE_LIMIT_DELAY = 5


def _urlopen(obj, timeout=DEFAULT_TIMEOUT):
    try:
        with urlopen(obj, timeout=timeout) as resp:
            return resp.read().decode("UTF-8")
    except HTTPError as e:
        if e.code == 404:
            raise NotFoundError("App not found(404).")
        else:
            raise ExtraHTTPError(
                "Google Play request failed. Status code {} returned.".format(e.code)
            )


def post(
    url: str, data: Union[str, bytes], headers: dict, timeout=DEFAULT_TIMEOUT
) -> str:
    last_exception = None
    rate_exceeded_count = 0
    for _ in range(MAX_RETRIES):
        try:
            resp = _urlopen(Request(url, data=data, headers=headers), timeout)
        except Exception as e:
            last_exception = e
            continue
        if "com.google.play.gateway.proto.PlayGatewayError" in resp:
            rate_exceeded_count += 1
            last_exception = Exception("com.google.play.gateway.proto.PlayGatewayError")
            time.sleep(RATE_LIMIT_DELAY * rate_exceeded_count)
            continue
        return resp
    raise last_exception


def get(url: str, timeout=DEFAULT_TIMEOUT) -> str:
    return _urlopen(url, timeout)
