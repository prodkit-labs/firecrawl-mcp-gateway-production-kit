# Web-Access Policy

The local gateway only allows reviewed fixture URLs. Arbitrary outbound URLs are
denied by default.

Production policies should define:

- allowed domains
- blocked domains and content classes
- timeout and retry limits
- storage and retention rules
- review process for new domains
- incident review for denied requests
