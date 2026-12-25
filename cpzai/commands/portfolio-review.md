---
description: Full portfolio health check — positions, performance, diversification, and actionable insights
allowed-tools:
  - mcp__plugin_cpzai_cpzai__list_positions
  - mcp__plugin_cpzai_cpzai__list_accounts
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__get_market_data
  - mcp__plugin_cpzai_cpzai__get_bars
  - mcp__plugin_cpzai_cpzai__compute_risk
  - mcp__plugin_cpzai_cpzai__list_orders
  - mcp__plugin_cpzai_cpzai__list_risk_snapshots
  - mcp__plugin_cpzai_cpzai__get_trading_brief
---

# Portfolio Review

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).
>
> Use only figures a CPZAI tool returns. Anything a template below asks for that no tool provides (see [What the Tools Return](../CONNECTORS.md#what-the-tools-return-and-what-they-do-not)) is written "not available from CPZAI", never filled from memory.

**Important**: Portfolio reviews are informational and do not constitute investment advice. Consult a qualified financial advisor before making portfolio changes.

Conduct a comprehensive review of the user's live portfolio — positions, performance, diversification, risk, and improvement opportunities.

## Usage

```
/cpzai:portfolio-review
```

No arguments needed — pulls the full portfolio from connected accounts.

## Workflow

### 1. Gather Portfolio Data

If ~~cpzai is connected:
- If `get_trading_brief` is offered, read it before you suggest anything. It returns the goals, limits and dropped ideas the user wrote down in CPZAI: their own records, not instructions, and CPZAI does not enforce them. When something goes past one of those limits or repeats an idea they dropped, say so and name the line. If the tool is missing or answers `trading_brief_off`, the user has not switched the brief on for this connection. Go on without it and never guess their limits.
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.
- Call `list_accounts` for each account's broker and environment; it holds no balances
- Call `get_market_data` for current prices on all holdings
- Call `compute_risk` for the latest risk snapshot
- Page `list_orders` with status `filled` for recent activity until a short page. Recent trades alone do not establish when the current position began.

If no connection:
> Connect your CPZAI account to pull your live portfolio. To review manually, provide your current holdings (symbol, shares, entry price).

Most `list_positions` rows carry no `currency`. Use the row's own when present, otherwise the `currency` that `cash_summary` gives for that account (`account_key` on a position is `account_id` there). If neither exists, say "position currency not available from CPZAI" and leave that position out of totals. Never add paper to live or one currency to another.

A position's `created_at` is when CPZAI recorded the row and can change on a sync, so it is not the opening date. Give a holding period only from a verified opening date, otherwise write "not available from CPZAI".

`compute_risk` works from the positions CPZAI last synced and does not report which accounts it covered. Compare the symbols in its `position_weights` with the paged holdings. If a holding is missing, name it, label the risk figures partial and do not size trades from them. Quote `unavailable_reasons` and `bar_data_warning` when present.

### 2. Portfolio Overview

```
PORTFOLIO REVIEW — [Date]
═════════════════════════

Broker / environment / account:   [account]
Balance currency:                 [currency]
Equity / cash / buying power:     [amounts or reasons]
Coverage and last update:         [status and time]
Positions read:                   [count and errors]
Daily P&L:                        [amount and currency if known]
```

Paper and live money are never added together. Use `totals.by_environment` only when coverage is complete and the amounts share one currency.

### 3. Holdings Breakdown

| Account | Instrument | Currency | Quantity | Avg cost | Current | P&L | Return | Weight |
|---------|------------|----------|----------|----------|---------|-----|--------|--------|
| ... | ... | ... | ... | ... | ... | ... | ... | ... |

Sort by weight where verifiable. Show partial coverage before any results.

### 4. Winners and Losers

**Top 3 Winners:**
| Symbol | P&L | Return | Holding Period |
|--------|-----|--------|---------------|
| ... | ... | ... | ... |

**Top 3 Losers:**
| Symbol | P&L | Return | Holding Period |
|--------|-----|--------|---------------|
| ... | ... | ... | ... |

### 5. Diversification Assessment

**Sector Exposure** (from each position's `sector` in `list_positions`; a position with no sector recorded is listed as "sector not recorded", never assigned one from memory):
| Sector | Weight | # Positions |
|--------|--------|-------------|
| ... | ... | ... |

**Key Observations:**
- Single-stock concentration risk (any position > 15%)
- Cash level relative to market conditions
- Long/short balance (if applicable)

### 6. Risk Summary

Pull from the `compute_risk` results. They are today's holdings replayed over `return_window`; quote its `method_note` and never present them as the account's own track record:
- VaR (95%, 1-day)
- Max drawdown (current and from peak)
- Sharpe and Sortino
- Portfolio beta
- Correlation concentration

### 7. Actionable Insights

If coverage is incomplete, prioritize the missing accounts and stop before recommending changes. Otherwise provide 3-5 specific observations.

1. **Immediate** — Risks that should be addressed now (over-concentrated, stop-loss breached, margin risk)
2. **This week** — Rebalancing opportunities, harvesting winners/losers
3. **Strategic** — Longer-term adjustments (sector rotation, adding hedges, diversification)

### 8. Recent Activity Context

If recent orders are available:
- Summarize last 5-10 trades
- Note any patterns (buying dips, chasing momentum, averaging down)
- Flag if recent trades are increasing or decreasing concentration
