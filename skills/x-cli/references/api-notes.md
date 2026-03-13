# X CLI API Notes

## What this repo wraps

A local CLI for common X API operations using OAuth 1.0a user-context credentials.

## Wrapped commands

- `whoami`
- `lookup-user`
- `timeline`
- `mentions`
- `search-recent`
- `bookmarks`
- `post`
- `thread`
- `delete`
- `like`
- `retweet`
- `raw`

## Docs pointers

Primary docs index:
- `https://docs.x.com/llms.txt`

Particularly relevant pages:
- authentication overview
- OAuth 1.0a signing
- v2 authentication mapping
- posts timelines/search docs
- rate limits

## Practical caveat

The X docs show many v2 endpoints supporting OAuth 1.0a user context, including timeline and recent search. In real usage, some apps/accounts still return endpoint-level `401 Unauthorized` despite valid credentials. Surface that honestly.
