"""Search, resolve, and fetch one allowed publisher page as Markdown."""

import argparse
from urllib.parse import urlsplit

from cse_adapter import search
from resolve_links import publisher_host
from search_serp import DEFAULT_QUERY, zenrows_get

DEFAULT_HOST = "docs.python.org"


def fetch_markdown(url, *, allowed_host=DEFAULT_HOST):
    allowed_host = allowed_host.strip().lower().rstrip(".")
    if not allowed_host or publisher_host(url) != allowed_host:
        raise ValueError("Use a public publisher URL on the allowed hostname.")
    if urlsplit(url).scheme != "https":
        raise ValueError("Use an HTTPS publisher URL.")

    response = zenrows_get(url, response_type="markdown")
    markdown = response.text.strip()
    if not markdown:
        raise RuntimeError("ZenRows returned an empty Markdown response.")
    return markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY)
    parser.add_argument("--host", default=DEFAULT_HOST, help="Exact publisher hostname to fetch")
    parser.add_argument("--country", default="us")
    args = parser.parse_args()
    allowed_host = args.host.strip().lower().rstrip(".")
    try:
        response = search(args.query, num=10, country=args.country)
        for item in response["items"]:
            link = item["link"]
            if publisher_host(link) == allowed_host and urlsplit(link).scheme == "https":
                markdown = fetch_markdown(link, allowed_host=allowed_host)
                print(f"Source: {link}\n")
                print(markdown)
                return
        raise RuntimeError(f"No resolved HTTPS result matched {allowed_host}.")
    except (ValueError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
