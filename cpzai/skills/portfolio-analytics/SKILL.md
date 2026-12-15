---
name: portfolio-analytics
description: Portfolio performance measurement — attribution, benchmarking, Sharpe decomposition, rebalancing, and reporting. Use when the user is reviewing portfolio performance, comparing to benchmarks, rebalancing, or generating reports.
---

# Portfolio Analytics

Measuring, attributing, and communicating portfolio performance.

## Performance Measurement

### Return Calculation

**Simple return:**
```
R = (V_end - V_start) / V_start
```
Use for single-period returns.

**Time-weighted return (TWR):**
```
TWR = Π(1 + R_i) - 1
```
Chains sub-period returns. Eliminates the effect of cash flows (deposits/withdrawals). This is the standard for comparing portfolio managers.

**Money-weighted return (IRR):**
Accounts for the timing and size of cash flows. Shows the investor's actual experience, including the impact of adding/removing capital.

**Use TWR for comparing strategies; use IRR for evaluating personal returns.**

### Annualization

```
Annualized Return = (1 + Total Return)^(D/periods) - 1
Annualized Volatility = Daily Volatility × √D
```

Use D = 252 for daily US equity sessions and D = 365 for daily crypto calendar returns. Count the return periods on that calendar. For mixed assets, align return intervals first and state the common sampling calendar.

### Benchmark Selection

Choose a benchmark that matches the strategy's investment universe and style:

| Strategy Type | Common Benchmark |
|--------------|-----------------|
| US large-cap long-only | S&P 500 (SPY) |
| US broad market | Russell 3000 (IWV) |
| US small-cap | Russell 2000 (IWM) |
| Market-neutral | 0% (absolute return) or T-bills |
| Global equity | MSCI ACWI |
| Fixed income | Bloomberg Aggregate (AGG) |
| 60/40 balanced | 60% SPY + 40% AGG |

A benchmark should be:
- Investable (you could buy it as an ETF)
- Representative of the opportunity set
- Known in advance (not selected after seeing results)

## Performance Attribution

### Brinson Attribution (Top-Down)

Decomposes excess return into allocation and selection effects.

**Allocation effect:** Did you overweight the right sectors?
```
Allocation_i = (w_portfolio_i - w_benchmark_i) × (R_benchmark_i - R_benchmark_total)
```

**Selection effect:** Did you pick the right stocks within each sector?
```
Selection_i = w_benchmark_i × (R_portfolio_i - R_benchmark_i)
```

**Interaction effect:**
```
Interaction_i = (w_portfolio_i - w_benchmark_i) × (R_portfolio_i - R_benchmark_i)
```

### Factor Attribution

Decomposes returns into factor exposures:

```
R_portfolio - R_f = α + β_market × (R_market - R_f) + β_size × R_size + β_value × R_value + ... + ε
```

Common factor models:
- **CAPM:** single factor (market)
- **Fama-French 3-factor:** market, size, value
- **Fama-French 5-factor:** + profitability, investment
- **Carhart 4-factor:** market, size, value, momentum

Alpha measures return unexplained by the chosen model. Use portfolio, market and risk-free returns from the same period. If the risk-free return is missing, mark Jensen’s alpha "not available from CPZAI".

## Portfolio Statistics

### Risk-Return Profile

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Return (ann.) | Annualized TWR | How much you made |
| Volatility (ann.) | σ × √D | How much it moved |
| Sharpe | (R - Rf) / σ | Return per unit of risk |
| Sortino | (R - Rf) / σ_down | Return per unit of downside risk |
| Max drawdown | Largest peak-to-trough | Worst-case loss |
| Calmar | R_ann / MaxDD | Return per unit of drawdown |
| Beta | Cov(R_p, R_m) / Var(R_m) | Market sensitivity |
| Jensen’s alpha | (R_p - R_f) - β × (R_m - R_f) | Return above the CAPM prediction |
| R² | Correlation² with benchmark | How much is explained by benchmark |

### Drawdown Analysis

Track all drawdown episodes:

| # | Start | Trough | Recovery | Depth | Duration | Recovery Time |
|---|-------|--------|----------|-------|----------|--------------|
| 1 | ... | ... | ... | -XX% | XX days | XX days |
| 2 | ... | ... | ... | -XX% | XX days | XX days |

Key insights:
- Are drawdowns getting deeper over time? (deteriorating strategy)
- How long does recovery take? (test investor patience)
- Do drawdowns coincide with market drawdowns? (systematic risk)

## Rebalancing

### When to Rebalance

**Calendar-based:** fixed schedule (daily, weekly, monthly, quarterly). Simple, predictable, lower turnover.

**Threshold-based:** rebalance when any position drifts more than X% from target weight. More responsive, but can increase turnover in volatile markets.

**Signal-based:** rebalance when the strategy signal changes. Most responsive, highest turnover.

### Rebalancing Costs

Every rebalance incurs:
- Transaction costs (commissions + spread + slippage)
- Tax consequences (realizing gains/losses)
- Market impact (large rebalances move prices)

Optimal rebalancing frequency balances tracking error against transaction costs. For most systematic strategies, weekly or monthly rebalancing is sufficient.

### Tax-Aware Rebalancing

- Harvest losses when possible (sell losers, buy correlated replacement)
- Prefer selling short-term losses over long-term losses (higher tax benefit)
- For US wash sales, check for acquisitions of substantially identical stock or securities from 30 days before through 30 days after the loss sale, including the sale date. See [IRS Publication 550](https://www.irs.gov/publications/p550).
- Consider holding period — long-term gains taxed at lower rate

## Reporting

### Daily Summary

```
Date: [Date]
Portfolio Value: $XX,XXX
Daily P&L: $X,XXX (X.X%)
MTD Return: X.X%
YTD Return: X.X%
Benchmark (SPY): X.X% (daily) / X.X% (YTD)
Active Return: X.X% (YTD)
```

### Monthly Report

Include:
1. Return summary (gross, net, benchmark, alpha)
2. Risk metrics (Sharpe, vol, drawdown, VaR)
3. Attribution (what drove returns — sectors, factors, specific positions)
4. Top/bottom contributors
5. Portfolio changes (new positions, exits)
6. Outlook / plan for next month

## CPZAI Tool Chaining for Portfolio Analytics

When ~~cpzai is connected, execute this workflow:

Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.

Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.

Use each position’s own `currency`. If absent, say "position currency not available from CPZAI". A balance currency applies only to that balance. Keep paper, live and different currencies separate. Exclude unknown currencies from totals and flag the gap.

Read `compute_risk` `account_coverage.source` and list `excluded_accounts` with their reasons. Check coverage against the paged holdings for the same accounts and environments, including live TradeStation positions. Compare counts and exposure only on a matching currency and valuation basis. Matching totals alone cannot prove coverage. For omitted or unverified accounts, identify the gaps, label risk partial and withhold portfolio-wide metrics, sizing and trade suggestions. A missing stored position does not mean zero exposure.

Use stable Alpaca position `id` where supplied. Older snapshots may have a new ID and `created_at` on every sync. A null date means the opening time is unavailable. Compare snapshots by broker, environment, account and exact instrument or contract. Never infer a trade, opening date or holding period from snapshot metadata. Require a verified opening date for a holding period, otherwise write "not available from CPZAI".

1. Use `list_accounts` to identify the requested scope. If balances are stale, report that and suggest a separate user-approved sync.
2. **`list_positions`** — get all holdings with quantity, entry price, and current P&L
3. **`cash_summary`**: account equity, cash and buying power as last synced (margin is not available from CPZAI)
4. **`get_market_data`** — fetch current prices for all held symbols (for real-time valuation)
5. **`compute_risk`** — get VaR, Sharpe, Sortino, beta, max drawdown, risk score
6. **`list_risk_snapshots`** — pull 30-day risk history for trend analysis
7. Page `list_orders` for filled orders over the past 30 days until a short page. Use these for activity only.

**Synthesize:** combine all data into a complete portfolio review:
- Compute weights only when all position values and current equity are verified within the same currency and environment.
- Run attribution by sector where `list_positions` records one (factor exposure is not available from CPZAI)
- Compare risk metrics to historical average from snapshots
- Flag concentration, correlation, and drawdown concerns
- Identify winners/losers and assess holding periods
