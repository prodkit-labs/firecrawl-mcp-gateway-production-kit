# Deployment

Start local:

```bash
uvicorn prodkit_web_gateway.app:app --reload
```

Before remote deployment:

- replace local token secrets
- use durable quota and audit storage
- configure egress and domain policies
- document provider retry and fallback rules
- run tests and the public boundary scan
