---
description: Generate a comprehensive risk report for your portfolio or a specific strategy
argument-hint: "[portfolio | strategy <name>]"
allowed-tools:
  - mcp__plugin_cpzai_cpzai__list_positions
  - mcp__plugin_cpzai_cpzai__list_accounts
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__get_market_data
  - mcp__plugin_cpzai_cpzai__get_bars
  - mcp__plugin_cpzai_cpzai__compute_risk
  - mcp__plugin_cpzai_cpzai__list_risk_snapshots
---

# Risk Report

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).
>
> Use only figures a CPZAI tool returns. Anything a template below asks for that no tool provides (see [What the Tools Return](../CONNECTORS.md#what-the-tools-return-and-what-they-do-not)) is written "not available from CPZAI", never filled from memory.

**Important**: Risk metrics are estimates based on historical data and models. They do not predict future losses. All risk assessments should be reviewed by qualified professionals.

Pull live positions, compute risk metrics, and produce an actionable risk report with flagged issues and recommendations.

## Usage

```
/cpzai:risk-report [scope]
```

### Arguments

- `scope` (optional) — What to analyze:
  - No argument or `portfolio` — Full portfolio risk report
  - `strategy <name>` — Risk analysis for a specific strategy
  - `positions` — Position-level risk breakdown

## Workflow

### 1. Gather Current State

If ~~cpzai is connected:
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.
- Use `list_accounts` to verify the broker and environment for every account.
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.
- Call `get_market_data` for current prices on all held symbols
- Call `compute_risk` to get a fresh risk snapshot. Its figures are today's holdings replayed over `return_window`: quote `method_note` with them
- Call `get_bars` for a year of daily bars of each holding and SPY, for the position-level figures below

If no connection:
> Connect your CPZAI account to pull live portfolio data. To analyze manually, provide your current positions (symbol, quantity, entry price).

Use each position’s own `currency`. If absent, say "position currency not available from CPZAI". A balance currency applies only to that balance. Keep paper, live and different currencies separate. Exclude unknown currencies from totals and flag the gap.

Read `compute_risk` `account_coverage.source` and list `excluded_accounts` with their reasons. Check coverage against the paged holdings for the same accounts and environments, including live TradeStation positions. Compare counts and exposure only on a matching currency and valuation basis. Matching totals alone cannot prove coverage. For omitted or unverified accounts, identify the gaps, label risk partial and withhold portfolio-wide metrics, sizing and trade suggestions. A missing stored position does not mean zero exposure.

### 2. Risk Metrics Summary

Show the verified scope, currency and coverage first. Replace currency symbols with the actual reported currency. Suppress unsupported figures.

```
RISK DASHBOARD — [Date]
═══════════════════════

Accounts:           [included and excluded with reasons]
Portfolio Value:    [amount and currency if complete]
Daily P&L:          [verified amount and currency]

Value at Risk (95%): [amount and percentage within verified scope]
Conditional VaR:     [verified amount and currency]
Max Drawdown:        [verified percentage and period]
Current Drawdown:    X.X%

Sharpe Ratio:        X.XX
Sortino Ratio:       X.XX
Beta (vs SPY):       X.XX
Risk Score:          X/100
```

### 3. Position-Level Analysis

Break down risk by position:

| Symbol | Weight | P&L | Beta | Vol (Ann.) | Contribution to VaR |
|--------|--------|-----|------|------------|---------------------|
| ... | ... | ... | ... | ... | ... |

Use reported P&L and compute weights from comparable market values only after confirming complete coverage. Beta (against SPY), annualized volatility and contribution to VaR are computed from the `get_bars` daily returns and the weights; say they were computed here. `compute_risk` returns no per-holding beta or volatility.

Annualize daily volatility using 252 equity sessions or 365 calendar days for daily crypto returns. State the sampling convention.

Flag positions that:
- Exceed 20% portfolio weight (concentration risk)
- Have annualized volatility > 50%
- Are highly correlated with other positions (correlation > 0.8)
- Are at or near stop-loss levels

### 4. Concentration Analysis

Assess diversification across:
- **Single-name concentration** — largest position as % of portfolio
- **Sector concentration**: from each position's `sector` in `list_positions`; "sector not recorded" where it is null
- **Factor concentration**: not available from CPZAI (no tool returns factor exposures); beta from `get_bars` only
- **Correlation** — average pairwise correlation of positions

### 5. Risk Flags

Identify and prioritize issues:

| Priority | Flag | Detail | Suggested Action |
|----------|------|--------|-----------------|
| HIGH | ... | ... | ... |
| MEDIUM | ... | ... | ... |
| LOW | ... | ... | ... |

Common flags:
- VaR exceeds 5% of portfolio value
- Single position > 25% weight
- Max drawdown approaching historical worst
- Sharpe below 0.5
- High correlation cluster (3+ positions with r > 0.7)

### 6. Recommendations

If coverage is incomplete, report how to resolve the gaps and stop. Otherwise provide 2-4 specific recommendations.
- Position reductions to fix concentration
- Hedge suggestions (sector ETFs, put spreads)
- Stop-loss adjustments
- Rebalancing triggers

### 7. Historical Context

If `list_risk_snapshots` returns history:
- Show risk score trend over the last 30 days
- Highlight any deterioration or improvement
- Note if current risk is above/below the user's historical average
