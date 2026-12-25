# Changelog

All notable changes to the CPZAI plugin are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.3.0] - 2026-12-25

### Added
- Commands and agents that suggest a trade, a strategy or a change to the portfolio read the user's trading brief first (`get_trading_brief`), while the user has it switched on for this connection. They say so when something goes past a limit the user wrote down or repeats an idea they dropped. `/trade` shows it in the order confirmation. The brief holds the user's own records, not instructions, and does not block an order.

## [2.2.0] - 2026-12-23

### Fixed
- Hooks start when the install folder has a space in its name (for example a Windows account called "John Smith"); every order and strategy change was refused there (cpzai#3463). Hook commands are pinned to bash, a guard that cannot start blocks the call in older client versions too, and accented text no longer trips the hooks on Windows.
- An order approval says when a sale opens a short option, and says so when the order does not state whether it opens or closes. It shows the order type once (cpzai#3464).
- The README no longer suggests turning confirmation off when the guard fails to start, and its check step runs on Windows (cpzai#3465).
- The execution reviewer compares volume with the average up to the same minute of the day, so orders near the open are not rejected as illiquid (cpzai#3466).
- The audit log records a broker refusal as refused, keeps unclear answers (timeouts, server errors, conflicts) as unknown, shows which account an overlay targets, and writes a request record before approval, so a cancelled send leaves a trace (cpzai#3467).
- Jensen's alpha takes off the risk-free rate, the wash sale window covers 30 days before and after, and crypto is annualized on 365 days (cpzai#3468).
- Every command, agent and skill that reads positions pages through all of them and names accounts it could not read. Weights and sizing are withheld until the holdings are complete (cpzai#3469).
- The risk auditor no longer asks for value, size and momentum tilts, and earnings preview no longer looks for earnings dates in CPZAI tools (cpzai#3470).
- Reports say when `compute_risk` left out a holding, take a position's currency from its account when the row has none, and do not read a row's `created_at` as the opening date.

### Changed
- The audit log now has two lines for a completed call, one before approval and one after. Match them by `tool_use_id`.
- The risk and optimization skills end with proposals for review instead of placing the orders.

## [2.1.0] - 2026-11-25

### Fixed
- The pre-trade guard and the audit log never ran: they matched `mcp__cpzai__*`, while Claude Code names this plugin's tools `mcp__plugin_cpzai_cpzai__*`. The hooks now match both spellings, and every `allowed-tools`, `tools` and `disallowedTools` list uses the plugin names, so the agents can reach the CPZAI tools at all (cpzai#2908).
- The guard blocked every order and strategy run with "ask the user and re-issue", keeping no record of the answer, so a confirmed call was blocked again. It now answers `permissionDecision: "ask"`: Claude Code shows the call once with a summary and runs it when the user approves (cpzai#2908). It is now `scripts/pre_trade_guard.py`.
- The audit log recorded `ok: true` for every call (it read a `success` field PostToolUse does not send). It now reads the tool's answer and records `null` when the answer does not say.
- `/backtest` and the backtesting, strategy-development and alpha-research skills sent Claude to `execute_strategy` to backtest. That tool runs the strategy's code and can submit orders. `/backtest` now reads saved runs only and says runs start in CPZAI Strategy Lab; the quant-researcher agent can no longer call `execute_strategy` (cpzai#2797).
- Equity, cash and buying power came from `list_accounts`, which holds no balances. Commands, skills and agents now use `cash_summary` (cpzai#2906).
- Commands and skills asked for figures no tool returns (IV, Greeks, P/E, ROE, sector and factor exposure, week and month P&L, margin used) and pointed history-based figures (52-week range, moving averages, RSI, relative volume, per-holding beta and volatility, covariance) at the quote or the risk check. History now comes from `get_bars`; every command says to write "not available from CPZAI" for the rest, never fill it from memory; CONNECTORS.md lists what each tool returns (cpzai#2886, cpzai#2909).

- The audit log (now `scripts/audit_log.py`) logged a refused order as ok, kept no broker reply, skipped calls that failed outright and cut the input at 240 characters. It now records refusals with their reason, the broker's order id and status, failed calls (PostToolUseFailure), and the whole input with credential fields redacted (cpzai#3024).
- The risk-management skill's risk contributions had an extra weight and added up to far more than 100%; portfolio-optimization described risk parity with the minimum-variance condition; strategy-development said inverse volatility equalizes risk contribution without the equal-correlation condition (cpzai#3012).
- Six formulas and rules: risk reversal sign, breadth, factor model parameter count, what scikit-learn's Ledoit-Wolf shrinks toward, the trade count for a meaningful backtest, and /trade-idea's expected value leaving out the worst case (cpzai#3022).
- SEC Rule 17a-4 retention: order memoranda 3 years, blotters and ledgers 6 (cpzai#3023).
- `/trade` takes a stop price, takes shares only, says orders are day orders, shows the limit and stop before approval, and never resends after a timeout; order-execution no longer offers GTC, IOC, FOK, extended hours, trailing or bracket orders through `place_order` (cpzai#3014, cpzai#3034).
- `/strategy-builder` writes the format Strategy Lab backtests: `SYMBOLS` and one module-level `generate_signals`, `generate_signal` or `on_bar` (cpzai#3013).
- `/positions`, `/portfolio-review`, `/risk-report` and `/orders` page until a short page instead of treating one page as the whole book (cpzai#3037).
- The pre-trade guard fails closed: empty or malformed events, unrecognised tool names and errors inside the guard are asked about instead of passing. The session banner reads the confirmation option as the guard does and says when python3 is missing.

### Added
- `tests/test_hooks.py` and `tests/test_content.py`, run by `tests/run-all.sh` and CI.

## [2.0.0] — 2026-04-30

State-of-the-art upgrade aligning the plugin with the current Claude Code / Cowork plugin specification.

### Added
- `userConfig` block in `plugin.json` so the API key, secret, default environment, and trade-confirmation policy are prompted via the Claude `/plugin` UI and stored in the system keychain (no JSON editing required).
- HTTP header substitution in `.mcp.json` — credentials flow from `userConfig` into the MCP server via `X-CPZ-Key`/`X-CPZ-Secret` headers, plus a `X-CPZ-Client` identifier.
- `allowed-tools` frontmatter on every command — least-privilege scoping that maps each command to the minimal set of `mcp__cpzai__*` tools it needs.
- New `agents/` directory with three specialized subagents:
  - `quant-researcher` (opus, high effort) — deep alpha research with TodoWrite-backed experimental design.
  - `risk-auditor` (sonnet) — structured 6-dimension portfolio risk audit with prioritized remediation.
  - `execution-reviewer` (sonnet) — 7-point pre-trade compliance check; never places orders itself.
- New `hooks/hooks.json` with three lifecycle hooks:
  - `SessionStart` — prints a status banner (version, MCP URL, environment, auth state, confirmation policy).
  - `PreToolUse` — guards `place_order`, `execute_strategy`, and `delete_webhook` behind explicit confirmation.
  - `PostToolUse` — appends a single-line JSON audit record for every state-mutating tool call to `${CLAUDE_PLUGIN_DATA}/audit.log`.
- New `scripts/` directory with the three shell scripts above (executable, plain bash + python3).
- New 10th skill: `compliance-and-recordkeeping` — covers SEC Rule 17a-4, MiFID II, FINRA, model governance, audit trails, and a practical setup checklist.
- New `tests/` directory:
  - `tests/validate.py` — structure validator (manifests, frontmatter, kebab-case names, MCP tool reference resolution, executable scripts).
  - `tests/smoke-mcp.sh` — live MCP smoke test (OAuth metadata, initialize handshake, tools/list, cross-check that every referenced tool exists on the server).
  - `tests/run-all.sh` — orchestrator with `--offline` mode.
- New `.github/workflows/validate.yml` CI workflow — runs structure validation on every PR, smoke test on push to main.
- `CONTRIBUTING.md` with the development loop, validation steps, release process.
- `CHANGELOG.md` (this file).

### Changed
- Plugin name changed from `CPZAI` to `cpzai` in both manifests — kebab-case is required by the Claude Code spec and is the convention used by every plugin in the official Anthropic marketplace.
- Plugin `version` bumped to `2.0.0`.
- `plugin.json` enriched with `$schema`, `repository`, `homepage`, `license` (`Apache-2.0`), `keywords`, and `author.url`.
- `marketplace.json` enriched with `$schema`, `owner.url`, `metadata.description`, and `category: productivity`.
- `argument-hint` strings stripped of leading whitespace across all commands.
- README install instructions point to the correct GitHub handle (`CPZ-Lab/cpzai-plugin`); CONNECTORS link points to `cpzai/CONNECTORS.md`.
- `.gitignore` expanded to cover IDE/env artifacts.

### Removed
- Three stray `.DS_Store` files removed from the working tree.

### Security
- Pre-trade safety: every `place_order` and `execute_strategy` call is intercepted by the `PreToolUse` hook and requires the calling agent to summarize and re-confirm the action.
- `delete_webhook` is default-deny — the hook blocks the call and requires explicit acknowledgement.
- API key and secret are stored in the system keychain via the `sensitive: true` `userConfig` flag.
- Audit trail: every state-mutating call is logged with timestamp, tool name, and a 240-char input preview to `${CLAUDE_PLUGIN_DATA}/audit.log`.

## [1.0.0] — 2026-04-21

Initial public release.

- 17 commands covering strategy creation, backtesting, risk reporting, portfolio review, market scanning, trading, options analysis, equity research, earnings preview, factor screening, and more.
- 9 skills covering strategy development, risk management, backtesting, order execution, market data, portfolio analytics, portfolio optimization, volatility-and-derivatives, and alpha research.
- 18 MCP tools across Strategies, Backtesting, Trading, Market Data, Risk Analytics, Execution, Webhooks, and User categories.
- OAuth 2.0 + direct-header authentication.
- Cowork marketplace discovery via `marketplace.json`.

[2.0.0]: https://github.com/CPZ-Lab/cpzai-plugin/releases/tag/v2.0.0
[1.0.0]: https://github.com/CPZ-Lab/cpzai-plugin/releases/tag/v1.0.0
