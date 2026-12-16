"""Return Zenrows organic results as the items list used by a CSE caller."""

import argparse
import sys

from resolve_links import resolve_link
from search_serp import DEFAULT_QUERY, search_google


def to_cse_items(organic_results, *, num=3):
    if not 1 <= num <= 10:
        raise ValueError("num must be between 1 and 10.")

    items = []
    # Walk the organic results in order, keeping up to num usable links.
    for result in organic_results:
        if not isinstance(result, dict):
            continue
        title = result.get("title")
        if not isinstance(title, str) or not title.strip():
            continue

        link = resolve_link(result.get("url"))
        if link is None:
            print("Skipped an organic result with an unresolved link.", file=sys.stderr)
            continue

        snippet = result.get("snippet")
        # Keep the field names the original Google caller already reads.
        items.append({
            "title": title,
            "snippet": snippet if isinstance(snippet, str) else "",
            "link": link,
        })
        if len(items) == num:
            break
    return {"items": items}


def search(query, *, num=3, start=1, country="us"):
    """Adapt a single Google page; start is the one-based CSE offset."""
    if not 1 <= num <= 10:
        raise ValueError("num must be between 1 and 10.")
    if not 1 <= start <= 91 or (start - 1) % 10:
        raise ValueError("This example supports page-aligned starts: 1, 11, ..., 91.")
    # CSE starts at 1 and 11; those map to Google results pages 1 and 2.
    page = (start - 1) // 10 + 1
    parsed = search_google(query, country=country, page=page)
    return to_cse_items(parsed["organic_results"], num=num)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY)
    parser.add_argument("--num", type=int, default=3)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--country", default="us")
    args = parser.parse_args()
    try:
        response = search(args.query, num=args.num, start=args.start, country=args.country)
    except (ValueError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")

    # Same loop as the original Google Custom Search example.
    for item in response.get("items", []):
        print(item["title"])
        print(item.get("snippet", ""))
        print(item["link"])
        print()


if __name__ == "__main__":
    main()
