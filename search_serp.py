"""Search Google with Zenrows. Install requests and set ZENROWS_API_KEY."""

import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

API_URL = "https://api.zenrows.com/v1/"
DEFAULT_QUERY = "Python pathlib documentation"


def zenrows_get(url, **options):
    # Load the local .env without replacing a key already set in the shell.
    load_dotenv(Path(__file__).with_name(".env"), interpolate=False)
    api_key = os.environ.get("ZENROWS_API_KEY", "").strip()
    if not api_key or api_key == "your-zenrows-api-key":
        raise RuntimeError("Set ZENROWS_API_KEY before running this script.")

    # Both the search and page fetch use the same endpoint and mode=auto.
    try:
        response = requests.get(
            API_URL,
            params={
                "apikey": api_key,
                "url": url,
                "mode": "auto",
                **options,
            },
            timeout=(10, 180),
            allow_redirects=False,
        )
    except requests.RequestException:
        # Requests exceptions can include the URL containing the API key.
        raise RuntimeError("The request did not complete. Check your connection or try again.") from None

    if not 200 <= response.status_code < 300:
        raise RuntimeError(f"The request ended with HTTP {response.status_code}.")
    return response


def search_google(query, *, country="us", page=1):
    query = query.strip()
    country = country.lower()
    if not query:
        raise ValueError("Provide a nonempty search query.")
    if not re.fullmatch(r"[a-z]{2}", country):
        raise ValueError("Provide a two-letter country code.")
    if page < 1:
        raise ValueError("Page must be at least 1.")

    # Query, language, country, and pagination belong in the Google URL.
    params = {"q": query, "hl": "en", "gl": country}
    if page > 1:
        params["start"] = (page - 1) * 10
    google_url = f"https://www.google.com/search?{urlencode(params)}"

    # Match the proxy country to gl and ask Extract for structured results.
    fetch_params = {
        "mode": "auto",
        "proxy_country": country,
        "extract": "auto",
    }
    response = zenrows_get(google_url, **fetch_params)
    try:
        payload = response.json()
    except ValueError:
        raise RuntimeError("Expected a JSON search response.") from None

    # Extract puts the structured data under parsed. An empty list is valid.
    parsed = payload.get("parsed") if isinstance(payload, dict) else None
    if not isinstance(parsed, dict) or not parsed:
        raise RuntimeError("Expected a nonempty parsed object in the search response.")
    if not isinstance(parsed.get("organic_results"), list):
        raise RuntimeError("Expected an organic_results list under parsed.")
    return parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY)
    parser.add_argument("--country", default="us")
    parser.add_argument("--page", type=int, default=1)
    args = parser.parse_args()
    try:
        parsed = search_google(args.query, country=args.country, page=args.page)
    except (ValueError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(parsed["organic_results"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
