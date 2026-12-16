# Google Custom Search to Zenrows

These Python examples replace a Google Custom Search JSON API call with Zenrows Fetch and Extract. The adapter preserves the `items` list with `title`, `snippet`, and `link` used by the original caller.

## Setup on Windows (PowerShell)

```powershell
git clone https://github.com/Techwithpraisejames/google-cse-to-zenrows.git
cd google-cse-to-zenrows
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace `your-zenrows-api-key` with your Zenrows API key. Git tracks the example file, not your local `.env`. If you already set `ZENROWS_API_KEY` in your shell, that value takes precedence.

## Run the examples

```powershell
.\.venv\Scripts\python.exe search_serp.py
.\.venv\Scripts\python.exe cse_adapter.py
.\.venv\Scripts\python.exe fetch_pages.py
```

- `search_serp.py` prints the complete parsed SERP for the default query, `Python pathlib documentation`.
- `resolve_links.py` resolves a Google `/goto` link by reading the redirect's `Location` header. Direct web URLs pass through unchanged. Unresolved links return `None`.
- `cse_adapter.py` maps the organic results to the original caller's `items` format.
- `fetch_pages.py` retrieves Markdown for up to three resolved search results.

To test a redirect separately, copy a real `/goto` link from the search output and pass it as an argument (replace the placeholder):

```powershell
.\.venv\Scripts\python.exe resolve_links.py "/goto?url=YOUR_REDIRECT_TOKEN"
```

## Adapter scope

`cse_list(q, num=10, start=1, siteSearch=None)` supports organic web results, page-aligned offsets (1, 11, ..., 91), and up to 10 returned items per call. The optional site filter uses Google's `site:` operator. Results with missing titles or unresolved links are skipped, so fewer than `num` items may be returned. Google SERPs can vary by query and location; this is a response-compatible adapter, not a complete implementation of the Custom Search JSON API.

On macOS or Linux, use `python3 -m venv .venv`, `cp .env.example .env`, and `.venv/bin/python` in place of the PowerShell Python path.
