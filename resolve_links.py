from urllib.parse import urlsplit

import requests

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


def resolve_link(url):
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

            if response.is_redirect and is_web_url(destination):
                target = urlsplit(destination)
                if target.hostname in GOOGLE_HOSTS and target.path == "/goto":
                    return None

                return destination
    except requests.RequestException:
        pass

    return None


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    print(resolve_link(parser.parse_args().url))
