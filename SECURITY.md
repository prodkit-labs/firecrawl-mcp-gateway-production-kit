# Security Policy

This repository is a reference kit for local web-access gateway controls, not a
managed security service.

Please do not report sensitive findings in public issues. Open a private
security advisory or contact the maintainers through the repository security
channel when available.

The local demo covers:

- local token validation
- per-tool scopes
- deterministic local quotas
- default-deny URL policy
- structured audit events
- provider fallback records

Before adapting this code for production, replace local stores and secrets with
durable infrastructure appropriate for your system.
