"""Search, resolve, and fetch one allowed publisher page as Markdown."""

import argparse
import re
from urllib.parse import urlsplit

from cse_adapter import search
from resolve_links import publisher_host
from search_serp import DEFAULT_QUERY, zenrows_get

DEFAULT_HOST = "docs.python.org"


def fetch_markdown(url, *, allowed_host=DEFAULT_HOST, country="us"):
    allowed_host = allowed_host.strip().lower().rstrip(".")
    # This example only fetches pages on the hostname you select.
    if not allowed_host or publisher_host(url) != allowed_host:
        raise ValueError("Use a public publisher URL on the allowed hostname.")
    if urlsplit(url).scheme != "https":
        raise ValueError("Use an HTTPS publisher URL.")

    country = country.lower()
    if not re.fullmatch(r"[a-z]{2}", country):
        raise ValueError("Provide a two-letter country code.")
    # Fetch the page as Markdown; this request does not use Extract.
    response = zenrows_get(url, proxy_country=country, response_type="markdown")
    markdown = response.text.strip()
    if not markdown:
        raise RuntimeError("The Markdown response body is empty.")
    return markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY)
    parser.add_argument("--host", default=DEFAULT_HOST, help="Exact publisher hostname to fetch")
    parser.add_argument("--country", default="us")
    parser.add_argument("--url", help="Fetch an already-resolved URL instead of searching")
    args = parser.parse_args()
    allowed_host = args.host.strip().lower().rstrip(".")
    try:
        # A direct URL lets you try Fetch without running the search first.
        if args.url:
            print(fetch_markdown(args.url, allowed_host=allowed_host, country=args.country))
            return
        response = search(args.query, num=10, country=args.country)
        # Fetch the first matching HTTPS result rather than every result.
        for item in response["items"]:
            link = item["link"]
            if publisher_host(link) == allowed_host and urlsplit(link).scheme == "https":
                markdown = fetch_markdown(link, allowed_host=allowed_host, country=args.country)
                print(f"Source: {link}\n")
                print(markdown)
                return
        raise RuntimeError(f"No resolved HTTPS result matched {allowed_host}.")
    except (ValueError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
