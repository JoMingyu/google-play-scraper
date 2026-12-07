import json
from itertools import chain
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, quote, urlsplit

from google_play_scraper.constants.element import ElementSpecs
from google_play_scraper.constants.regex import Regex
from google_play_scraper.constants.request import Formats
from google_play_scraper.exceptions import NotFoundError
from google_play_scraper.utils.request import DEFAULT_TIMEOUT, get


def search(
    query: str,
    n_hits: int = 30,
    lang: str = "en",
    country: str = "us",
    *,
    timeout: Optional[float] = DEFAULT_TIMEOUT,
) -> List[Dict[str, Any]]:
    if n_hits <= 0:
        return []

    query = quote(query)
    url = Formats.Searchresults.build(query=query, lang=lang, country=country)
    try:
        dom = get(url, timeout=timeout)
    except NotFoundError:
        url = Formats.Searchresults.fallback_build(query=query, lang=lang)
        dom = get(url, timeout=timeout)

    matches = Regex.SCRIPT.findall(dom)  # take out script blocks from dom

    dataset = {}

    for match in matches:
        key_match = Regex.KEY.findall(match)
        value_match = Regex.VALUE.findall(match)

        if key_match and value_match:
            key = key_match[0]
            value = json.loads(value_match[0])

            dataset[key] = value

    blocks = dataset.get("ds:4")
    if not blocks or not blocks[0] or len(blocks[0]) < 2:
        return []
    sections = blocks[0][1] or []
    featured = []
    regular = []
    for section in sections:
        if not isinstance(section, list):
            continue
        if len(section) > 23 and section[23] and len(section[23]) > 16:
            card = section[23][16]
            if card:
                row = {
                    k: spec.extract_content(card)
                    for k, spec in ElementSpecs.SearchResultOnTop.items()
                }
                if not row["appId"]:
                    link = ElementSpecs.SearchDetailLink.extract_content(card)
                    if link:
                        row["appId"] = parse_qs(urlsplit(link).query).get("id", [None])[
                            0
                        ]
                if row["appId"]:
                    featured.append(row)
        if len(section) > 22 and section[22]:
            regular.extend(section[22][0] or [])

    results = []
    seen = set()
    for row in chain(
        featured,
        (
            {
                k: spec.extract_content(card)
                for k, spec in ElementSpecs.SearchResult.items()
            }
            for card in regular
        ),
    ):
        if row["appId"] and row["appId"] not in seen:
            results.append(row)
            seen.add(row["appId"])
            if len(results) == n_hits:
                break
    return results
