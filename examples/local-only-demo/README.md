# Local-Only Demo

Run the gateway without network access or provider credentials:

```bash
python examples/local-only-demo/demo_client.py
```

The demo issues a local token and calls `crawl_url`, `search_web_fixture`, and
`extract_page` against reviewed fixtures.
