# Troubleshooting

## Missing Token

Create a token through `/demo/token` and send it as `Authorization: Bearer`.

## Missing Scope

Check the tool table in the README and issue a token with the required scope.

## URL Not Allowed

Use one of the reviewed fixture URLs or add a reviewed fixture before testing.

## Quota Exhausted

Restart the local process or increase `WEB_GATEWAY_QUOTA_LIMIT` for demo work.
