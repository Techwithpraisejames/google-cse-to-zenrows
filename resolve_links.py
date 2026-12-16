"""Try one Google /goto redirect; this is not a Zenrows API feature."""

import argparse
import ipaddress
import re
from urllib.parse import urljoin, urlsplit

import requests

GOOGLE_ORIGIN = "https://www.google.com"
GOOGLE_HOSTS = {"google.com", "www.google.com"}
REDIRECTS = {301, 302, 303, 307, 308}


def publisher_host(url):
    """Return a valid publisher hostname, or None for unsupported URLs."""
    if not isinstance(url, str) or "\\" in url:
        return None
    if any(ch.isspace() or ord(ch) < 32 for ch in url):
        return None
    try:
        parts = urlsplit(url)
        host = parts.hostname
        default_port = {"https": 443, "http": 80}.get(parts.scheme)
        if (
            default_port is None
            or not host
            or parts.username is not None
            or parts.password is not None
            or parts.port not in (None, default_port)
        ):
            return None
    except ValueError:
        return None

    host = host.rstrip(".").lower()
    if "." not in host or host in GOOGLE_HOSTS or host.endswith(".google.com"):
        return None
    if host.endswith((".localhost", ".local", ".internal", ".test", ".invalid")):
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*", host):
            return host
    return None


def resolve_link(raw_url):
    """Return a publisher URL, or None when the link cannot be resolved."""
    # A direct publisher link can pass through without an HTTP request.
    if publisher_host(raw_url):
        return raw_url
    if not isinstance(raw_url, str) or "\\" in raw_url:
        return None
    if any(ch.isspace() or ord(ch) < 32 for ch in raw_url):
        return None

    # Attach the Google origin to relative links without decoding the token.
    candidate = urljoin(GOOGLE_ORIGIN, raw_url) if raw_url.startswith("/goto?") else raw_url
    try:
        parts = urlsplit(candidate)
        if (
            parts.scheme != "https"
            or parts.netloc not in GOOGLE_HOSTS
            or parts.path != "/goto"
            or not parts.query
            or parts.fragment
        ):
            return None
    except ValueError:
        return None

    # Read the Location header without opening the publisher page.
    try:
        with requests.get(
            candidate, allow_redirects=False, timeout=(5, 20), stream=True
        ) as response:
            location = response.headers.get("Location")
            if response.status_code in REDIRECTS and publisher_host(location):
                return location
    except requests.RequestException:
        return None

    # Leave opaque or nested redirects unresolved instead of guessing a URL.
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    args = parser.parse_args()
    resolved = resolve_link(args.url)
    if resolved is None:
        parser.exit(1, "Could not resolve a publisher URL.\n")
    print(resolved)


if __name__ == "__main__":
    main()
