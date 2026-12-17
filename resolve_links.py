from urllib.parse import urlsplit

import requests

from search_serp import zenrows_get

GOOGLE_HOSTS = {"google.com", "www.google.com"}


def is_web_url(url):
    if not isinstance(url, str):
        return False

    try:
        parts = urlsplit(url)
        return (
            parts.scheme in ("http", "https")
            and bool(parts.hostname)
            and parts.username is None
            and parts.password is None
        )
    except ValueError:
        return False


def is_publisher_url(url):
    if not is_web_url(url):
        return False

    host = urlsplit(url).hostname
    return host not in GOOGLE_HOSTS | {"consent.google.com", "accounts.google.com"}


def resolve_link(url, country="us"):
    if not isinstance(url, str):
        return None

    if url.startswith("/goto?"):
        url = f"https://www.google.com{url}"

    if not is_web_url(url):
        return None

    parts = urlsplit(url)

    if parts.hostname not in GOOGLE_HOSTS or parts.path != "/goto":
        return url

    if parts.scheme != "https" or parts.netloc not in GOOGLE_HOSTS:
        return None

    try:
        with requests.get(
            url, allow_redirects=False, timeout=15, stream=True
        ) as response:
            destination = response.headers.get("Location")

            if response.is_redirect and is_publisher_url(destination):
                return destination
    except requests.RequestException:
        pass

    try:
        response = zenrows_get(url, proxy_country=country)
        destination = response.headers.get("Zr-Final-Url")
        if is_publisher_url(destination):
            return destination
    except RuntimeError:
        pass

    return None


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--country", default="us")
    args = parser.parse_args()
    print(resolve_link(args.url, country=args.country))
