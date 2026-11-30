"""Corrections to upstream's Kleinanzeigen URL parser for location URLs.

Kleinanzeigen's own canonical search URLs carry the place in the path, with a
trailing code segment holding the location id and radius:

* ``/s-braunschweig/thinkpad-t14/k0l2448r20`` — keyword, place, 20 km
* ``/s-fahrraeder/braunschweig/c217l2448r10`` — category, place, 10 km
* ``/s-fahrraeder/braunschweig/rennrad/k0c217l2448r10`` — all three

Upstream's ``parse_kleinanzeigen_url`` only knows ``?locationStr=`` and so
reads the code segment as the search keyword and the place slug as a category
— ``parse_search_url`` then told the model to search for "k0l2448r20" with no
location at all.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import unquote, urlparse

_LOCATION_CODE = re.compile(r"^(k\d+)?(?:c\d+)?l\d+(?:r(\d+))?$")
# Price, page and attribute filters (preis:10:50, seite:2, anbieter:privat,
# anzeige:angebote) are `name:value` path segments; none of them is a place or
# a keyword.
_NON_TERM_SEGMENT = re.compile(r":")


def fix_location_url(url: str, parsed: dict[str, Any]) -> dict[str, Any]:
    """Return `parsed` with place, radius and keyword read from a location URL."""
    segments = [s for s in unquote(urlparse(url).path).strip("/").split("/") if s]
    if not segments:
        return parsed
    match = _LOCATION_CODE.match(segments[-1])
    if match is None:
        return parsed

    has_keyword = match.group(1) is not None
    has_category = "c" in segments[-1].split("l", 1)[0]
    terms = [s for s in segments[:-1] if not _NON_TERM_SEGMENT.search(s)]

    fixed = {
        k: v
        for k, v in parsed.items()
        if k not in {"path_keyword", "subcategory", "category_slug"}
    }
    if has_keyword and terms:
        fixed["path_keyword"] = terms.pop().replace("-", " ")
    if terms:
        fixed["location"] = terms.pop().removeprefix("s-").replace("-", " ")
    if has_category and terms:
        fixed["category_slug"] = terms[0]
    if match.group(2):
        fixed["radius"] = int(match.group(2))
    return fixed
