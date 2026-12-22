# Engineering guide

The single source of engineering rules for this repository. REVIEW.md says what a
reviewer checks; CONTRIBUTING.md walks through adding a command, skill, agent or hook.

## What this repo is

The public (Apache-2.0) marketplace and source of the `cpzai` plugin (README.md names
the clients): 17 commands, 10 skills, 3 agents, an MCP server entry and safety hooks.
It is Markdown, JSON manifests, two Python hook scripts and one shell hook. There is
no build step and no dependency beyond `bash` and `python3` on the user's machine.

- `.claude-plugin/marketplace.json`: the catalog. Its one plugin has `source: ./cpzai`.
- `cpzai/`: the plugin (`.claude-plugin/plugin.json`, `.mcp.json`, `commands/`,
  `skills/`, `agents/`, `hooks/hooks.json`, `scripts/`).
- `tests/`: structure validator, hook tests, content tests, live smoke test.

Default branch: `main`. Merging deploys no server, but it publishes: this repository
is the marketplace, so every new install and every marketplace update gets `main` as
it stands. Treat a merge as a release. Editing a checkout does not change a copy that
is already installed.

`.github/workflows/validate.yml` would run the offline tests on pushes and PRs to
`main`, and the live smoke test (read-only calls to production) on pushes to `main`
and manual runs. GitHub Actions is billing-locked for this org, so every run fails at
startup: CI does not run, and the local checks below are the only gate.

## Setup

```bash
git clone https://github.com/CPZ-Lab/cpzai-plugin.git && cd cpzai-plugin
python3 --version   # standard library only; checked on 3.9.6 and 3.14.7, CI pins 3.12
```

Nothing to install and no environment variables. The hook tests strip the plugin's
option variables when they run the guard and the banner, and send the audit log to a
temp directory, so they never read your settings or write a real log. For the git
hooks you also need `prek` and `gitleaks` on `PATH` (checked with 0.6.1 and 8.30.1).

## Check

```bash
make check   # = bash tests/run-all.sh --offline; about 3 seconds, no network
```

| What | Command |
|------|---------|
| Structure only (manifests, frontmatter, tool names, executable bits) | `make validate` |
| Hook and content tests | `make test` |
| One test | `python3 tests/test_hooks.py PreTradeGuard.test_a_confirmed_call_is_not_blocked_again` |
| Lint, format, typecheck | none configured; `tests/validate.py` is the structure lint |

## Invariants

- **A person approves every state change.** `hooks/hooks.json` matches all nine
  state-changing tools (`place_order`, `execute_strategy`, `create_strategy`,
  `update_strategy`, `configure_overlay`, `create_webhook`, `delete_webhook`,
  `sync_portfolio`, `create_connection`) for PreToolUse, PostToolUse and
  PostToolUseFailure, under both names: `mcp__plugin_cpzai_cpzai__<tool>` (the name
  inside the plugin) and `mcp__cpzai__<tool>` (a standalone server). A matcher with
  only the short name never fires. A new state-changing tool joins all three matchers,
  both scripts' tool sets and `tests/test_hooks.py`.
- **The guard asks, and fails closed.** `scripts/pre_trade_guard.py` answers
  `permissionDecision: "ask"`, so approval happens in the client's own prompt, never on
  the model's word. Unreadable events, unknown tool names and errors inside the guard
  are asked about. The PreToolUse entry keeps `"onFailure": "block"`,
  and its command ends in `exit 2` so older clients block too. Every hook command
  double-quotes the script path and keeps `"shell": "bash"`: PowerShell prints a quoted
  path instead of running it and exits 0, which would let the call through. Only
  `require_trade_confirmation` set to false/0/no/off turns asking off, and
  `scripts/session-start.sh` must read that option exactly as the guard does.
- **Safe defaults.** `default_environment` defaults to `paper` and
  `require_trade_confirmation` to `true` in `plugin.json`. Keep both.
- **Least privilege.** A command's `allowed-tools` lists only what it calls. Only
  `/trade` allows `place_order`. Nothing allows `execute_strategy`: it runs strategy
  code and can submit orders, and no tool starts a backtest (`/backtest` reads saved
  runs). Agents list their tools explicitly and all three disallow `place_order` and
  `execute_strategy`; only `quant-researcher` may create or update strategies.
- **Audit log** (`scripts/audit_log.py`): one JSON line per guarded request
  before approval and one per completion, including failures and refusals.
  Match by `tool_use_id` when supplied. `ok` is false on an error or refusal and null when no
  answer is readable or a call failed unanswered; a failed trading call says to
  reconcile with `list_orders` before resubmitting; credential-like fields are redacted
  while `*_id` fields are kept; `create_connection` configuration is logged as key names
  only; the input is never cut short; the file is appended to and kept at mode 0600.
- **Tool names are real.** Every CPZAI tool in `allowed-tools`, `tools` and
  `disallowedTools` is spelled `mcp__plugin_cpzai_cpzai__<tool>` and is in `LIVE_TOOLS`
  (`tests/validate.py`): kept by hand from `tools/list`, never compared with production.
- **No invented figures.** Ask only for figures a tool returns (`cpzai/CONNECTORS.md`
  lists them); write anything else as "not available from CPZAI", never from memory.
  Every command carries that rule (`tests/test_content.py` checks it); skills and agents
  follow it unchecked. Position and order lists are paged until a short page.
- **Secrets and public content.** Credentials only via `userConfig` with
  `sensitive: true` and `${user_config.*}` header substitution in `.mcp.json`; never in
  files, tests or fixtures. This repo is public: no internal hostnames, customer
  names, private repository names, local paths or emails.
- **Version moves together.** A release bumps `cpzai/.claude-plugin/plugin.json`, the
  `X-CPZ-Client` header in `cpzai/.mcp.json`, `PLUGIN_VERSION` in
  `scripts/session-start.sh`, the README badge and config example, the config example
  in `cpzai/CONNECTORS.md`, and adds a `CHANGELOG.md` entry. No test checks they match.

## Dangerous commands (owner only)

| Command | Why |
|---------|-----|
| `bash tests/run-all.sh` (without `--offline`), `bash tests/smoke-mcp.sh` | Calls the production MCP server (the URL in `cpzai/.mcp.json`). Owner only. |
| Merge or push to `main` | Publishes the plugin to every marketplace user. Owner only. |
| `git tag v<version> && git push --tags` | Release tag. Owner only. |
| Loading this plugin into a client with real credentials (`--plugin-dir ./cpzai`, `plugin install`) | Connects to production with a real account; `/trade` can place orders. Owner only. |

## Where to read next

| Doc | Read it for |
|-----|-------------|
| `REVIEW.md` | What reviewers check and how severe it is |
| `CONTRIBUTING.md` | Adding a command, skill, agent or hook; versioning |
| `cpzai/CONNECTORS.md` | Tool reference: what each tool returns, auth, the guard |
| `README.md` | Install and the command, skill and agent tables |
| `CHANGELOG.md` | What changed in each release |
| `tests/validate.py` | `LIVE_TOOLS` and the structure rules |

## Local hooks

Install once per clone:

```bash
prek install --allow-missing-config -t pre-commit -t pre-push
```

Pre-commit (`.pre-commit-config.yaml`): merge-conflict markers, added files over 2 MB,
private keys, and `gitleaks` on staged changes. Pre-push: the added-file size check and
`make check`. Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`,
`refactor:`, `test:`, `chore:`) and carry no AI attribution or co-author trailers.
