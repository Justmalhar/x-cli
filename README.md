# x-agent-cli

A small open-source CLI for agents and developers to control X/Twitter through the X API.

## Why this exists

Most agent workflows need the same boring primitives over and over:
- verify auth
- read the connected account
- look up users
- read timelines and mentions
- search posts
- create posts and threads
- delete / like / retweet
- hit raw endpoints when needed

This repo packages those operations into one deterministic JSON-speaking CLI so agents can use it without rewriting OAuth plumbing every time.

## Current status

Early but usable.

Implemented:
- OAuth 1.0a signing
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

Not implemented yet:
- media upload
- OAuth 2.0 PKCE login flow bootstrap
- account analytics abstraction
- ads API helpers
- rate-limit aware retry/backoff helpers

## Install

### Option 1: run directly

```bash
python3 src/x_agent_cli/cli.py whoami --config ./x-config.json
```

### Option 2: editable install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
x-agent-cli whoami --config ./x-config.json
```

## Config

Provide a config JSON file with these keys:

```json
{
  "api_key": "...",
  "api_secret": "...",
  "access_token": "...",
  "access_token_secret": "..."
}
```

The CLI checks config in this order:
1. `--config /path/to/file.json`
2. `X_CONFIG_PATH`
3. `~/.openclaw/workspace/.openclaw/x-config.json`

## Examples

```bash
x-agent-cli whoami
x-agent-cli lookup-user justmalhar
x-agent-cli timeline --username justmalhar --max-results 20
x-agent-cli mentions --max-results 20
x-agent-cli search-recent "from:justmalhar AI" --max-results 10
x-agent-cli post "Hello world" --dry-run
x-agent-cli thread $'One\n---\nTwo\n---\nThree' --dry-run
x-agent-cli raw GET /2/users/me
```

## Notes on auth reality

X API auth is a bit of a circus.

The docs indicate many v2 endpoints support OAuth 1.0a user context, including timelines and recent search. In practice, some apps/accounts still get endpoint-level `401` or product-tier failures despite valid credentials. This repo reports those errors honestly instead of pretending the read succeeded.

## Agent usage

This repo also includes an OpenClaw skill under `skills/x-cli/` so agents can discover and use the CLI consistently.

## License

MIT
