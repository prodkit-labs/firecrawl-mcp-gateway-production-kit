# Security Model

Every local tool call follows this order:

1. Authenticate the token.
2. Check the tool scope.
3. Consume local quota and record estimated cost units.
4. Enforce URL policy for crawl and extract tools.
5. Call the selected provider adapter.
6. Record an audit event.

For production, replace local token secrets, in-memory quotas, and fixture
providers with durable systems that match your risk model.
