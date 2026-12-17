import json
import os
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.zenrows.com/v1/"
DEFAULT_QUERY = "Python pathlib documentation"


def zenrows_get(url, **options):
    params = {
        "apikey": os.environ["ZENROWS_API_KEY"],
        "url": url,
        "mode": "auto",
        **options,
    }

    try:
        response = requests.get(
            API_URL, params=params, timeout=180, allow_redirects=False
        )
    except requests.RequestException:
        raise RuntimeError("Unable to complete the HTTP request.") from None

    if response.status_code != 200:
        try:
            code = response.json().get("code", "unknown")
        except (ValueError, AttributeError):
            code = "unknown"

        raise RuntimeError(f"Zenrows returned HTTP {response.status_code} ({code}).")

    return response


def search_google(query, country="us", page=1):
    google_params = {
        "q": query,
        "hl": "en",
        "gl": country,
    }
    if page > 1:
        google_params["start"] = (page - 1) * 10

    url = f"https://www.google.com/search?{urlencode(google_params)}"

    # match the proxy location to the Google search market
    response = zenrows_get(
        url,
        proxy_country=country,
        extract="auto",
    )

    parsed = response.json().get("parsed")

    if not isinstance(parsed, dict) or not parsed:
        raise ValueError("No structured search results returned.")

    return parsed


if __name__ == "__main__":
    results = search_google(DEFAULT_QUERY)
    print(json.dumps(results, indent=2, ensure_ascii=False))
