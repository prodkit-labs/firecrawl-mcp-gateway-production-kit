# Provider Boundary

Provider integrations belong behind adapters. The gateway should record:

- attempted provider
- selected provider
- provider status
- fallback reason
- estimated cost units

The local fixture provider is the default so the quickstart remains runnable
without external credentials.
