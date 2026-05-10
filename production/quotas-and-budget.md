# Quotas And Budget

The local quota store limits calls per subject and tool. Each successful call
also returns estimated cost units:

- `crawl_url`: 3
- `search_web_fixture`: 1
- `extract_page`: 2

Production systems should move quota and budget state to durable storage and
review retry behavior carefully because retries can multiply cost.
