"""Fetch Google's organic search results with Zenrows."""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

DEFAULT_QUERY = "Python pathlib documentation"
API_URL = "https://api.zenrows.com/v1/"


def zenrows_get(url, **options):
    # Read the repo's .env without overriding a key set in the shell.
    load_dotenv(Path(__file__).with_name(".env"), interpolate=False)
    api_key = os.getenv("ZENROWS_API_KEY", "").strip()
    if api_key in ("", "your-zenrows-api-key"):
        raise RuntimeError("Set ZENROWS_API_KEY before running this script.")

    params = {
        "apikey": api_key,
        "url": url,
        "mode": "auto",
        **options,
    }
    try:
        response = requests.get(API_URL, params=params, timeout=(10, 180), allow_redirects=False)
    except requests.RequestException:
        # The underlying exception can include the API key in the request URL.
        raise RuntimeError("The request did not complete.") from None
    if not 200 <= response.status_code < 300:
        raise RuntimeError(f"The request ended with HTTP {response.status_code}.")
    return response


def search_google(query, *, country="us", page=1):
    query, country = query.strip(), country.lower()
    if not query or page < 1 or not re.fullmatch(r"[a-z]{2}", country):
        raise ValueError("Use a nonempty query, a two-letter country code, and a page of 1 or higher.")

    # Google reads the query and page offset from the search URL.
    google_params = {"q": query, "hl": "en", "gl": country}
    if page > 1:
        google_params["start"] = (page - 1) * 10
    url = f"https://www.google.com/search?{urlencode(google_params)}"

    # Apply the same country to the proxy and request structured results.
    fetch_params = {
        "mode": "auto",
        "proxy_country": country,
        "extract": "auto",
    }
    response = zenrows_get(url, **fetch_params)
    try:
        parsed = response.json()["parsed"]
        if isinstance(parsed["organic_results"], list):
            return parsed  # An empty results list is valid.
    except (ValueError, KeyError, TypeError):
        pass
    raise RuntimeError("Expected parsed.organic_results to be a list.")


if __name__ == "__main__":
    try:
        results = search_google(DEFAULT_QUERY)
    except (ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from None
    print(json.dumps(results["organic_results"], ensure_ascii=False, indent=2))
