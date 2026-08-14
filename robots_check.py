"""
robots.txt compliance gate. Any HTML-scraping source MUST call
is_allowed() before fetching a URL. If disallowed, the source must
skip that URL rather than fetch it — no exceptions, no bypassing.
"""

from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from functools import lru_cache
import logging

logger = logging.getLogger("chennai_biz_scraper.robots")

_USER_AGENT = "ChennaiBizCollectorBot/1.0 (+public-business-directory-research)"


@lru_cache(maxsize=256)
def _get_parser(scheme: str, netloc: str) -> RobotFileParser:
    robots_url = f"{scheme}://{netloc}/robots.txt"
    rp = RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
    except Exception as exc:  # noqa: BLE001
        # If robots.txt can't be read, fail CLOSED (treat as disallowed)
        # rather than assume permission.
        logger.warning("Could not read %s (%s) — treating as disallowed", robots_url, exc)
        rp = None
    return rp


def is_allowed(url: str, user_agent: str = _USER_AGENT) -> bool:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return False

    rp = _get_parser(parsed.scheme, parsed.netloc)
    if rp is None:
        return False

    try:
        return rp.can_fetch(user_agent, url)
    except Exception:  # noqa: BLE001
        return False
