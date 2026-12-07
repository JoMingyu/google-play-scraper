import json
from typing import Dict, Optional

from google_play_scraper.constants.element import ElementSpecs
from google_play_scraper.constants.regex import Regex
from google_play_scraper.constants.request import Formats
from google_play_scraper.exceptions import GooglePlayScraperException, NotFoundError
from google_play_scraper.utils.request import DEFAULT_TIMEOUT, post


def permissions(
    app_id: str,
    lang: str = "en",
    country: str = "us",
    *,
    timeout: Optional[float] = DEFAULT_TIMEOUT,
) -> Dict[str, list]:
    dom = post(
        Formats.Permissions.build(lang=lang, country=country),
        Formats.Permissions.build_body(app_id),
        {"content-type": "application/x-www-form-urlencoded"},
        timeout=timeout,
    )

    matches = json.loads(Regex.PERMISSIONS.findall(dom)[0])
    frame = matches[0]
    if frame[2] is None:
        if len(frame) > 5 and frame[5] and frame[5][0] == 5:
            raise NotFoundError("Permissions unavailable for {}".format(app_id))
        raise GooglePlayScraperException("Missing permissions response")
    container = json.loads(frame[2])

    result = {}

    for permission_items in container:
        if isinstance(permission_items, list) and permission_items:
            if len(permission_items[0]) == 2:
                # rearrange layout to fit ElementSpecs
                permission_items = [["Uncategorized", None, permission_items, None]]

            for permission in permission_items:
                if permission:
                    result[ElementSpecs.PermissionType.extract_content(permission)] = (
                        ElementSpecs.PermissionList.extract_content(permission)
                    )

    return result
