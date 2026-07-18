---
name: x-cli
description: Use the local X/Twitter CLI for common X API operations: verify credentials, inspect the connected account, look up users, read timelines or mentions, search recent posts, create posts or threads, delete posts, like/unlike, retweet/unretweet, and call raw endpoints. Trigger when a user asks to read or publish on X/Twitter, inspect tweet/post data, debug X auth or permissions, or perform repeated X API operations from the workspace.
---

# X CLI

Use this skill when you need direct, repeatable X API operations from the workspace instead of ad-hoc shell snippets.

## Quick start

Run the CLI:

```bash
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py whoami
```

If the repo is installed as a package:

```bash
x-agent-cli whoami
```

Read `references/api-notes.md` when you need auth caveats or docs pointers.

## Core workflow

1. Verify auth with `whoami`.
2. Use the narrowest wrapped command that matches the task.
3. Use `raw` only for documented endpoints that are not yet wrapped.
4. If X returns `401`, `403`, or product-limit errors, report that cleanly instead of guessing.

## Source packet workflow

If the user provides reviewed public X/Twitter source packets, do not load
credentials just to re-fetch the same content. OpenClaw users may prepare these
packets with
[`@xquik/tweetclaw`](https://github.com/Xquik-dev/tweetclaw). See the
[Xquik X data source](https://github.com/Xquik-dev/x-twitter-scraper).

Expected packet fields:

- `source_url`: original public post URL
- `author`: public handle or display name
- `captured_at`: collection or review time
- `text`: post or thread text
- `public_metrics`: reviewed public counts when relevant
- `notes`: why the source matters

Use packets this way:

1. Summarize packet provenance and any missing fields.
2. Run `x-agent-cli` only for explicit gaps, verification, or approved actions.
3. Keep packet evidence separate from fresh CLI JSON.
4. Never ask for API keys, tokens, or config files when packet text is enough.

## Common commands

```bash
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py whoami
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py lookup-user justmalhar
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py timeline --username justmalhar --max-results 50
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py mentions --max-results 20
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py search-recent "from:justmalhar AI" --max-results 10
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py post "Hello world" --dry-run
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py thread $'One\n---\nTwo' --dry-run
python3 /home/node/.openclaw/workspace/research-repos/x-agent-cli/src/x_agent_cli/cli.py raw GET /2/users/me
```

## Guardrails

- Prefer `--dry-run` for posting, threading, or deleting during planning.
- Do not claim timeline or analytics data was read if the endpoint failed.
- Treat public metrics and native account analytics as different capabilities.

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.
