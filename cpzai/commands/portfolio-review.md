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
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.
- Call `list_accounts` for each account's broker and environment; it holds no balances
- Call `get_market_data` for current prices on all holdings
- Call `compute_risk` for the latest risk snapshot
- Page `list_orders` with status `filled` for recent activity until a short page. Recent trades alone do not establish when the current position began.

If no connection:
> Connect your CPZAI account to pull your live portfolio. To review manually, provide your current holdings (symbol, shares, entry price).

Use each position’s own `currency`. If absent, say "position currency not available from CPZAI". A balance currency applies only to that balance. Keep paper, live and different currencies separate. Exclude unknown currencies from totals and flag the gap.

Use stable Alpaca position `id` where supplied. Older snapshots may have a new ID and `created_at` on every sync. A null date means the opening time is unavailable. Compare snapshots by broker, environment, account and exact instrument or contract. Never infer a trade, opening date or holding period from snapshot metadata. Require a verified opening date for a holding period, otherwise write "not available from CPZAI".

Read `compute_risk` `account_coverage.source` and list `excluded_accounts` with their reasons. Check coverage against the paged holdings for the same accounts and environments, including live TradeStation positions. Compare counts and exposure only on a matching currency and valuation basis. Matching totals alone cannot prove coverage. For omitted or unverified accounts, identify the gaps, label risk partial and withhold portfolio-wide metrics, sizing and trade suggestions. A missing stored position does not mean zero exposure.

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
