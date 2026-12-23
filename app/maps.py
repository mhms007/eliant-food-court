"""Turn whatever Google Maps link the owner pastes into an embeddable map URL.

Accepts a short share link (maps.app.goo.gl/...), a full place link
(google.com/maps/place/...), an embed link, or a whole <iframe> snippet.
"""
import re
import urllib.error
import urllib.request
from urllib.parse import quote, unquote_plus, urlparse

SHORT_HOSTS = {"maps.app.goo.gl", "goo.gl", "g.co"}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _expand(url: str) -> str:
    """Follow a short link's redirects (without loading Google Maps itself)."""
    opener = urllib.request.build_opener(_NoRedirect)
    for _ in range(5):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            opener.open(req, timeout=6)
            return url
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location")
            if e.code not in (301, 302, 303, 307, 308) or not loc:
                return url
            url = loc
            if "/maps" in url:
                return url
        except Exception:
            return url
    return url


def is_embed(url: str) -> bool:
    return "/maps/embed" in url or "output=embed" in url


def map_urls(raw: str) -> tuple[str, str, bool]:
    """Return (embed_url, share_link, ok). ok is False when no map could be made."""
    raw = (raw or "").strip()
    if not raw:
        return "", "", True
    m = re.search(r'src="([^"]+)"', raw)  # a pasted <iframe ...> snippet
    if m:
        raw = m.group(1)
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    if is_embed(raw):
        return raw, "", True

    url = _expand(raw) if urlparse(raw).netloc.lower() in SHORT_HOSTS else raw
    coords = (re.search(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", url)
              or re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", url)
              or re.search(r"[?&](?:q|query|ll|destination)=(-?\d+\.\d+),\s*(-?\d+\.\d+)", url))
    place = re.search(r"/maps/place/([^/@?]+)", url)
    name = unquote_plus(place.group(1)) if place else ""
    ftid = re.search(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)", url)

    if coords and ftid:
        lat, lng = coords.groups()
        embed = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d1500!2d" + lng + "!3d" + lat +
                 "!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s" + quote(ftid.group(1)) +
                 "!2s" + quote(name or "Location") + "!5e0!3m2!1sen!2slk!4v1!5m2!1sen!2slk")
    elif coords:
        embed = "https://maps.google.com/maps?q=" + ",".join(coords.groups()) + "&z=17&output=embed"
    elif name:
        embed = "https://maps.google.com/maps?q=" + quote(name) + "&z=17&output=embed"
    else:
        return "", raw, False
    return embed, raw, True
