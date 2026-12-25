# Connectors

## Overview

Plugin files reference the CPZAI MCP server (key `cpzai` in `.mcp.json`). Claude Code names a plugin's bundled MCP tools `mcp__plugin_<plugin>_<server>__<tool>`, so the CPZAI tools surface as `mcp__plugin_cpzai_cpzai__<tool_name>` (for example `mcp__plugin_cpzai_cpzai__place_order`). A standalone server you add yourself under the name `cpzai` surfaces as `mcp__cpzai__<tool_name>`; the hooks match both. The placeholder `~~cpzai` is used in skill and command prose as a reminder that the tools require the CPZAI MCP server to be connected: without valid credentials, every call returns `401 Unauthorized`.

## Authentication

The CPZAI MCP connector supports two authentication methods.

### OAuth 2.0 (recommended for Claude.ai / Cowork / Desktop)

Authentication flows through the Claude Connectors directory.

1. Claude redirects the user to the CPZAI authorization page.
2. The user enters their API key and secret (or signs in via SSO if enabled).
3. Claude receives an access token and manages refresh automatically.

OAuth metadata is published at `https://mcp.cpz-lab.com/.well-known/oauth-authorization-server` and supports PKCE (`S256`). Available scopes: `read`, `write`, `trade`.

### Direct API headers (Claude Code / custom MCP clients)

The plugin's `cpzai/.mcp.json` wires `userConfig` values into HTTP headers automatically:

```json
{
  "mcpServers": {
    "cpzai": {
      "type": "http",
      "url": "https://mcp.cpz-lab.com/mcp",
      "headers": {
        "X-CPZ-Key": "${user_config.cpz_api_key}",
        "X-CPZ-Secret": "${user_config.cpz_api_secret}",
        "X-CPZ-Client": "claude-plugin/2.3.0"
      }
    }
  }
}
```

The user supplies the key and secret via the `/plugin` configuration UI. Both fields are flagged `sensitive: true` in the manifest, so they are stored in the system keychain (or `~/.claude/.credentials.json` where keychain is unavailable) — never written to plain `settings.json`.

| Header | Source | Notes |
|--------|--------|-------|
| `X-CPZ-Key` | `userConfig.cpz_api_key` | Substituted at MCP server start |
| `X-CPZ-Secret` | `userConfig.cpz_api_secret` | Substituted at MCP server start |
| `X-CPZ-Client` | Hardcoded plugin version | Allows the server to attribute traffic to plugin builds |

## Available Tools

The CPZAI MCP server's main tools are below; `tools/list` has the full current catalog. Every tool carries a safety annotation per the [Model Context Protocol specification](https://modelcontextprotocol.io/specification/server/tools).

| Category | Tool | Annotation | Description |
|----------|------|------------|-------------|
| Strategies | `list_strategies` | `readOnlyHint` | Filter by status, type, title; pagination via `limit`/`offset` |
| Strategies | `get_strategy` | `readOnlyHint` | Fetch one strategy by UUID |
| Strategies | `create_strategy` | write | Create a new strategy with optional Python code |
| Strategies | `update_strategy` | write | Patch any field on an existing strategy |
| Backtesting | `get_backtest_results` | `readOnlyHint` | List saved backtest runs, optionally filtered by strategy. Does not start a run |
| Backtesting | `get_backtest_result` | `readOnlyHint` | One saved run: configuration, result, code. Does not start a run |
| Trading | `list_orders` | `readOnlyHint` | Filter by status, symbol, side, strategy |
| Trading | `list_positions` | `readOnlyHint` | Filter by account or symbol and page through all results |
| Trading | `list_accounts` | `readOnlyHint` | Connected accounts: broker, environment (paper/live), tradable. No balances |
| Trading | `cash_summary` | `readOnlyHint` | Cash, buying power and equity per account, with `coverage`, `as_of` and `stale` |
| Trading | `export_transactions` | `readOnlyHint` | Fills by fill time, for statements |
| Trading | `place_order` | **`destructiveHint`** | Place an order through a connected broker |
| Trading | `sync_portfolio` | write | Force-sync positions, balances, and orders across brokers |
| Market Data | `get_market_data` | `readOnlyHint` | Real-time quotes (price, change, bid/ask, volume) for stocks, ETFs and crypto. Not option contracts |
| Market Data | `get_bars` | `readOnlyHint` | Historical OHLCV bars (intraday, daily, weekly, monthly) over a date range |
| Risk | `list_risk_snapshots` | `readOnlyHint` | Historical risk snapshots for trend analysis |
| Risk | `compute_risk` | write | Compute a fresh portfolio risk snapshot (VaR/Sharpe/drawdown/exposures) |
| Execution | `execute_strategy` | **`destructiveHint`** | Run a strategy's code. It can submit orders. It is not a backtest |
| Webhooks | `list_webhooks` | `readOnlyHint` | View configured webhook subscriptions |
| Webhooks | `create_webhook` | write | Subscribe to platform events; signing secret returned once |
| Webhooks | `delete_webhook` | **`destructiveHint`** | Remove a webhook subscription |
| User | `get_profile` | `readOnlyHint` | Authenticated user profile and subscription tier |
| User | `get_trading_brief` | `readOnlyHint` | The goals, limits and dropped ideas the user wrote down in CPZAI. Listed only while the user has it switched on for this connection |

## What the Tools Return (and What They Do Not)

Commands, skills and agents use only figures a tool returns. Where a template asks for something no tool provides, write **not available from CPZAI** in its place. Never fill it from memory or general knowledge; if the user supplies a figure, label it as user-supplied.

| Figure | Where it comes from |
|--------|--------------------|
| Holdings: quantity, average cost, market value, unrealized P&L | `list_positions` (page until a short page; read `account_errors`) |
| Sector of a holding | `list_positions` `sector`, when recorded. Often null: then "sector not recorded", never a guess |
| Equity, cash, buying power per account | `cash_summary` with source, timestamp, currency and any balance error |
| Which accounts exist, paper or live, tradable | `list_accounts` (it holds no balances) |
| Current price, day change, bid/ask, today's volume | `get_market_data` |
| 52-week range, moving averages, RSI, relative volume, average daily volume, realized volatility, per-holding beta, correlations, covariance | Computed from `get_bars` daily bars (a year for 52-week figures, SPY bars for beta) |
| Portfolio VaR, Sharpe, Sortino, max drawdown, beta, alpha, concentration, holdings correlation | `compute_risk`. These are today's holdings at today's weights replayed over `return_window`; quote its `method_note`, never call them the account's track record |
| Saved backtest metrics | `get_backtest_results`, `get_backtest_result` |
| Fills for statements | `export_transactions` |
| The user's goal, loss and size limits, what they never trade, dropped ideas, and why they run a strategy | `get_trading_brief`. Never inferred from positions or past chats |

### The trading brief

The user writes it on their page [My trading brief](https://ai.cpz-lab.com/trading-brief) and switches it on for each connection there. Nothing is shared before that. A client that was already open lists the tool after it connects again, so start a new session after switching it on. After switching off, the tool answers with `trading_brief_off`.

What it returns are the user's own records, not instructions and not advice. CPZAI does not enforce the limits in it: an order that goes past one is still placed when the user approves it.

### Account coverage

- Page `list_positions` from `offset` zero. Increase the offset by the number returned until a page is shorter than `limit`. Read `account_errors` on every page. An unread account has unknown holdings.
- Match `list_accounts`, `list_positions` and `cash_summary` by broker, environment and `account_id`. Display each missing balance with its `error`, `error_code` or `coverage` reason. Describe `not_synced` as no synced balance, `no_balance_source` as no source and `broker_unreadable` as an unsuccessful broker read. Report position errors separately. A verified zero is a valid amount.
- Most `list_positions` rows carry no `currency`. Use the row's own when present, otherwise the `currency` that `cash_summary` gives for that account (`account_key` on a position is `account_id` there). If neither exists, say "position currency not available from CPZAI" and leave that position out of totals. Never add paper to live or one currency to another.
- A position's `created_at` is when CPZAI recorded the row and can change on a sync, so it is not the opening date. Give a holding period only from a verified opening date, otherwise write "not available from CPZAI".
- `compute_risk` works from the positions CPZAI last synced and does not report which accounts it covered. Compare the symbols in its `position_weights` with the paged holdings. If a holding is missing, name it, label the risk figures partial and do not size trades from them. Quote `unavailable_reasons` and `bar_data_warning` when present.

**Not available from any CPZAI tool:** option chains, implied volatility, IV rank or percentile, Greeks, put/call ratio, skew and term structure; company fundamentals (P/E, ROE, margins, revenue, EPS, estimates, market cap, dividends, earnings dates); factor exposures or tilts; margin used; week or month account P&L; per-position contribution to VaR (compute it from `get_bars` covariance if needed and say so); starting a backtest.

**Backtests:** no CPZAI tool starts one. Run it in CPZAI Strategy Lab (ai.cpz-lab.com), then read it with `get_backtest_results`. Never call `execute_strategy` to backtest: it runs the strategy's code and can submit orders.

## Plugin-Side Safety Layers

Three safety layers wrap destructive tools — they apply automatically when the plugin is enabled.

### 1. Command-level least privilege

Every command in `cpzai/commands/` declares `allowed-tools` listing only the MCP tools it actually needs. A command without an MCP entry cannot call MCP. Example:

```yaml
allowed-tools:
  - mcp__plugin_cpzai_cpzai__list_accounts
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__list_positions
  - mcp__plugin_cpzai_cpzai__get_market_data
  - mcp__plugin_cpzai_cpzai__place_order
  - mcp__plugin_cpzai_cpzai__list_orders
```

### 2. PreToolUse safety hook

`cpzai/hooks/hooks.json` registers a `PreToolUse` hook for every state-changing CPZAI tool (`place_order`, `execute_strategy`, `create_strategy`, `update_strategy`, `configure_overlay`, `create_webhook`, `delete_webhook`, `sync_portfolio`, `create_connection`), under both tool spellings. The hook script (`cpzai/scripts/pre_trade_guard.py`) answers `permissionDecision: "ask"`: Claude Code shows you the call with a summary (for an order: side, quantity, symbol, type, price, account, and your default environment) and runs it once you approve. You are asked once per call, and an approved call goes through; there is no block-and-retry loop. The guard fails closed: an event it cannot read, a tool name it does not recognise, or an error inside it is asked about, never let through. It needs a working `python3`; the session banner runs it and shows `guard=OFF` when it does not answer (for example the `/usr/bin/python3` stub on a Mac without the developer tools). The hook entry has `"onFailure": "block"` (Claude Code 2.1.295 and later): a guard that cannot start, exits with an error or times out blocks the call instead of letting it through.

`add_to_watchlist` and `remove_from_watchlist` are not guarded: they change a list of at most 10 symbols to watch, move no money, place nothing and are undone by the opposite call, and asking on each would train you to approve without reading.

The default environment is a reminder, not an account check: the order input carries the account id, not its environment, so the hook cannot see whether the account is paper or live. `/cpzai:trade` and the execution-reviewer agent check the account's `environment` with `list_accounts` before an order.

Keep confirmation enabled. A blocked hook needs a working Python interpreter and executable scripts. Review the error and fix the installation before trying again.

### 3. Audit log

The guard appends a `PreToolUse` request to `audit.log` in the plugin data directory before permission. The prompt flags sell-to-open orders as opening a short option. The request proves neither approval nor submission. A cancellation can leave only this record.

`cpzai/scripts/audit_log.py` appends a completion on `PostToolUse` or `PostToolUseFailure`. Match events by `tool_use_id` when supplied. Here is an example completion.

```json
{"ts":"2026-11-25T13:00:13Z","event":"PostToolUse","tool":"mcp__plugin_cpzai_cpzai__place_order","ok":true,"input":{"account_id":"PA3...","broker_credential_id":"...","symbol":"AAPL","side":"buy","order_type":"limit","quantity":10,"price":200.5},"order_id":"alp-123","status":"accepted"}
```

A definitive refusal sets `ok` to false. An affirmative reply sets it to true. A request alone, lost reply or uncertain write leaves it null. Check `list_orders` and reconcile with the broker before considering another submission. The reply supplies `order_id` and `status` when available. The log retains the full redacted input, including overlay target account identifiers. Connection configuration is recorded as field names only. The log persists across plugin updates.

## Privacy Policy

See our privacy policy at [mcp.cpz-lab.com/privacy](https://mcp.cpz-lab.com/privacy).

## Getting an API Key

1. Sign up at [ai.cpz-lab.com](https://ai.cpz-lab.com)
2. Go to **Settings → API Keys**
3. Generate a new key pair
4. On first plugin use, paste the key and secret when Claude prompts. They are stored in your system keychain.
