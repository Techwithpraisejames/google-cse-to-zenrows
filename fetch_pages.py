from cse_adapter import cse_list
from search_serp import zenrows_get, DEFAULT_QUERY


def fetch_markdown(url, country="us"):
    response = zenrows_get(
        url,
        proxy_country=country,
        response_type="markdown",
    )

    return response.text


if __name__ == "__main__":
    results = cse_list(DEFAULT_QUERY, num=3)

    for item in results["items"]:
        markdown = fetch_markdown(item["link"])

        print(f"\nSource: {item['link']}\n")
        print(markdown)
