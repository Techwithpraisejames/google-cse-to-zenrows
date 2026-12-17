# Google Custom Search API Alternatives

Python examples that demonstrate how to migrate an application from Google Custom Search JSON API to live Google search results using [Zenrows Fetch](https://www.zenrows.com/products/fetch) and [Extract](https://docs.zenrows.com/extract/introduction). The adapter preserves the `items` structure consumed by the original application, and the final example retrieves the pages behind the search results as Markdown.

Companion code for the Zenrows article **Google Custom Search API Alternatives**.

## Features

- Retrieves structured Google search results with `mode=auto`, `extract=auto`, and a US proxy by default.
- Maps the returned web results to the original application's `title`, `snippet`, and `link` fields.
- Resolves Google `/goto` redirects using the HTTP `Location` header, with Zenrows Fetch as a fallback when the direct request does not return a publisher URL.
- Supports page-aligned search offsets and basic site filtering in the CSE adapter.
- Retrieves Markdown content for up to three resolved search results.
- Demonstrates the same search and page retrieval operations through Zenrows MCP in GitHub Copilot.

## Prerequisites

- Python 3.10 or later
- A Zenrows API key ([create a free account](https://app.zenrows.com/register))
- For the optional MCP example: VS Code with GitHub Copilot and Node.js with `npx`

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Techwithpraisejames/google-cse-to-zenrows.git
cd google-cse-to-zenrows
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

macOS and Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Configuration

Copy the example environment file.

macOS and Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your Zenrows API key:

```dotenv
ZENROWS_API_KEY=your-zenrows-api-key
```

The Python scripts load the API key from `.env` using `python-dotenv`.

## Project structure

```text
google-cse-to-zenrows/
├── .env.example
├── .gitignore
├── cse_adapter.py    # maps Google results to the original CSE item format
├── fetch_pages.py    # retrieves the resolved pages as Markdown
├── LICENSE
├── README.md
├── requirements.txt
├── resolve_links.py  # looks up publisher URLs from Google redirects
└── search_serp.py    # retrieves structured Google search results
```

## How it works

```text
Google search query
  ↓
search_serp.py: Fetch + Extract return the structured SERP
  ↓
resolve_links.py: resolve Google redirect URLs
  ↓
cse_adapter.py: map usable results to the CSE items format
  ↓
fetch_pages.py: fetch the pages as Markdown
```

The adapter reads either `organic_results` or `web_results`, both observed or documented response groups. It skips entries without a title or a resolved URL. The original application can continue reading `response["items"]` and the three result fields it already uses.

## Running the project

Retrieve Google's search results as structured JSON:

```bash
python search_serp.py
```

Run the response-compatible CSE adapter:

```bash
python cse_adapter.py
```

Resolve one Google redirect by copying a full `/goto` URL from a fresh search response and replacing the placeholder below:

```bash
python resolve_links.py "<full /goto URL>"
```

Fetch up to three pages behind the resolved results:

```bash
python fetch_pages.py
```

## Output

In the December 16, 2026 test, the search script returned seven web results for `Python pathlib documentation`. The adapter printed the following resolved result:

```text
Python Guide | Quantum Repository
Explore advanced features of the pathlib module tailored for Linux environments, improving the way you handle filesystem paths with Python. Code Examples. CopyRead more
https://www.slash-root.com/code/path.html
```

The page retrieval script then successfully returned Markdown from three publisher pages in a later run. Each page is preceded by its source URL.

```text
Source: https://www.slash-root.com/code/path.html

Quantum Repository
...
## Understanding the Pathlib Module in Python
```

Output shortened for brevity. Google search results and redirect resolution can vary between requests. With the original direct-only resolver, one run resolved one of seven links; another successfully resolved and fetched three pages. The updated resolver uses Fetch's `Zr-Final-Url` header when the direct request does not reveal a publisher URL.

## Using Zenrows MCP

Connect the [Zenrows MCP server](https://docs.zenrows.com/mcp/overview) to your MCP-compatible client. The following prompts were tested using GitHub Copilot in VS Code.

In Copilot Chat, ask the Zenrows MCP server to extract the Google results:

> Use only the Zenrows MCP extract tool to retrieve Google search results for https://www.google.com/search?q=Python+pathlib+documentation&hl=en&gl=us. Use automatic extraction and US geolocation. Return the first three web results as JSON, including their titles, snippets, and original URLs. If the tool fails, report the error without falling back to other tools or guessing destination URLs.

The test returned three records with Google `/goto` URLs. For page retrieval, use a verified publisher URL:

> Use only the Zenrows MCP scrape tool to retrieve https://www.slash-root.com/code/path.html as Markdown. Return the page content. If the tool fails, report the error without using alternative tools.

Both operations were successfully tested in VS Code with GitHub Copilot on December 16, 2026.

## Adapter scope

`cse_list(q, num=10, start=1, siteSearch=None)` supports up to ten returned items per call, page-aligned offsets (1, 11, ..., 91), and site inclusion through Google's `site:` operator. The adapter does not reproduce all Custom Search JSON API parameters, engine configuration, or response metadata. Unresolved URLs can reduce the number of items returned. Fetch fallback requests consume credits for successful retrievals.

## Technologies

- Python
- Requests
- python-dotenv
- Zenrows Fetch, Extract, and MCP
- GitHub Copilot (optional MCP example)

## Related article

Google Custom Search API Alternatives (Zenrows)

## License

[MIT](LICENSE)
