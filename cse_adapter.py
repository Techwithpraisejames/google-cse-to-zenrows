from search_serp import search_google, DEFAULT_QUERY
from resolve_links import resolve_link


def cse_list(q, num=10, start=1, siteSearch=None, *, country="us"):
    if not 1 <= num <= 10:
        raise ValueError("num must be between 1 and 10.")

    if start not in range(1, 92, 10):
        raise ValueError("Supported starts are 1, 11, ..., 91.")

    if siteSearch:
        q = f"{q} site:{siteSearch}"

    # convert the one-based result index to a page number
    page = (start - 1) // 10 + 1
    results = search_google(q, country=country, page=page)

    # handle both result group names returned by Extract
    web_results = results.get("organic_results") or results.get("web_results") or []
    items = []

    for result in web_results:
        link = resolve_link(result.get("url"), country=country)

        if not link or not result.get("title"):
            continue

        items.append({
            "title": result["title"],
            "snippet": result.get("snippet") or "",
            "link": link,
        })

        if len(items) == num:
            break

    return {"items": items}


if __name__ == "__main__":
    response = cse_list(DEFAULT_QUERY, num=3)

    for item in response["items"]:
        print(item["title"])
        print(item["snippet"])
        print(item["link"])
        print()
