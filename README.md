# Google Custom Search to Zenrows

These Python examples replace a Google Custom Search JSON API call with the Zenrows Google Search Scraper. The adapter keeps the `items` list with `title`, `snippet`, and `link` that the original example reads.

## Setup on Windows (PowerShell)

```powershell
git clone https://github.com/Techwithpraisejames/google-cse-to-zenrows.git
cd google-cse-to-zenrows
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace `your-zenrows-api-key` with your Zenrows API key. The scripts load `.env` from the repository folder. Git tracks the example file, not your local `.env`. If you already set `ZENROWS_API_KEY` in your shell, that value takes precedence.

## Run the examples

```powershell
.\.venv\Scripts\python.exe search_serp.py
.\.venv\Scripts\python.exe cse_adapter.py
.\.venv\Scripts\python.exe fetch_pages.py
```

- `search_serp.py` prints the organic results for the default query, `Python pathlib documentation`.
- `resolve_links.py` handles direct publisher URLs and Google `/goto` links that return a publisher URL in a redirect. The adapter skips links it cannot resolve.
- `cse_adapter.py` prints results using the original caller's `items` format.
- `fetch_pages.py` fetches the first resolved result on `docs.python.org` as Markdown. To check Fetch separately, pass a direct URL:

```powershell
.\.venv\Scripts\python.exe fetch_pages.py --url https://docs.python.org/3/library/pathlib.html
```

On macOS or Linux, use `python3 -m venv .venv`, `cp .env.example .env`, and `.venv/bin/python` in place of the PowerShell Python path.
