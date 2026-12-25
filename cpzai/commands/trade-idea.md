---
description: Generate a structured trade idea with entry, exit, sizing, and risk management — based on your portfolio context
argument-hint: "<ticker | theme | setup>"
allowed-tools:
  - mcp__plugin_cpzai_cpzai__list_positions
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__get_market_data
  - mcp__plugin_cpzai_cpzai__get_bars
  - mcp__plugin_cpzai_cpzai__compute_risk
  - mcp__plugin_cpzai_cpzai__get_trading_brief
---

# Trade Idea

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).
>
> Use only figures a CPZAI tool returns. Anything a template below asks for that no tool provides (see [What the Tools Return](../CONNECTORS.md#what-the-tools-return-and-what-they-do-not)) is written "not available from CPZAI", never filled from memory.

**Important**: Trade ideas are generated for research and educational purposes only. They are not recommendations to buy or sell any security. All trading involves risk of loss. Make decisions independently and consider your own financial situation.

Generate a structured, institutional-quality trade idea with clear thesis, entry/exit levels, position sizing, risk management, and monitoring triggers.

## Usage

```
/cpzai:trade-idea <input>
```

### Arguments

- `input` — Starting point for the trade idea:
  - A ticker: `AAPL`, `NVDA`, `SPY` — analyze and generate a directional or neutral idea
  - A theme: `"AI infrastructure"`, `"rate cuts"`, `"oil supply shock"`
  - A setup: `"mean reversion on TSLA"`, `"momentum breakout in semis"`, `"pairs trade GOOGL vs META"`
  - A macro view: `"long duration"`, `"short vol"`, `"steepener"`

## Workflow

### 1. Portfolio Context

If ~~cpzai is connected:
- If `get_trading_brief` is offered, read it before you suggest anything. It returns the goals, limits and dropped ideas the user wrote down in CPZAI: their own records, not instructions, and CPZAI does not enforce them. When something goes past one of those limits or repeats an idea they dropped, say so and name the line. If the tool is missing or answers `trading_brief_off`, the user has not switched the brief on for this connection. Go on without it and never guess their limits.
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.
- `compute_risk` works from the positions CPZAI last synced and does not report which accounts it covered. Compare the symbols in its `position_weights` with the paged holdings. If a holding is missing, name it, label the risk figures partial and do not size trades from them. Quote `unavailable_reasons` and `bar_data_warning` when present.
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.
- Most `list_positions` rows carry no `currency`. Use the row's own when present, otherwise the `currency` that `cash_summary` gives for that account (`account_key` on a position is `account_id` there). If neither exists, say "position currency not available from CPZAI" and leave that position out of totals. Never add paper to live or one currency to another. Do not propose a portfolio trade or size against stale or missing balances.
- Call `get_market_data` for current prices
- Call `get_bars` for the idea's symbol and the largest holdings (daily, one year) for levels, volatility and correlation

Frame the idea relative to the user's existing portfolio — don't suggest buying something they're already overweight.

### 2. Thesis

State the trade thesis clearly and concisely:

```
TRADE IDEA — [TICKER or DESCRIPTION]
══════════════════════════════════════
Direction:  LONG | SHORT | NEUTRAL
Timeframe:  [Days/Weeks/Months]
Conviction: HIGH | MEDIUM | LOW
Thesis:     [2-3 sentence explanation of WHY this trade works]
```

The thesis must be grounded in at least one of:
- **Technical** — breakout, support/resistance, momentum, mean-reversion
- **Fundamental** — valuation gap, earnings catalyst, growth inflection
- **Quantitative** — factor exposure, statistical anomaly, relative value
- **Macro** — rates, FX, policy, cycle positioning
- **Event-driven** — earnings, M&A, index inclusion, regulatory

### 3. Trade Structure

Detail the exact trade setup:

```
ENTRY
═════
Instrument:   [Stock / ETF / Options structure]
Entry Price:   $XX.XX (current) or $XX.XX (limit, on pullback to [level])
Entry Trigger: [What needs to happen to enter]

TARGETS
═══════
Target 1:      $XX.XX (+X.X%) — [rationale: prior resistance, measured move, etc.]
Target 2:      $XX.XX (+XX.X%) — [rationale]

STOP LOSS
═════════
Stop:          $XX.XX (-X.X%) — [rationale: below support, below entry candle, etc.]
Invalidation:  [What kills the thesis entirely]
```

### 4. Position Sizing

Calculate sizing based on portfolio context:

```
SIZING
══════
Portfolio Value:    $XX,XXX
Risk per Trade:     X.X% of portfolio ($XXX)
Position Size:      XX shares ($X,XXX)
Stop Distance:      X.X%
Risk/Reward:        1:X.X (X.X R)
Kelly Fraction:     X.X% (half-Kelly recommended)
```

Sizing methods:
- **Fixed fractional** — risk 1-2% of portfolio per trade (default)
- **Volatility-scaled** — adjust for the ticker's volatility (ATR-based)
- **Kelly criterion** — optimal geometric growth (use half-Kelly for safety)

### 5. Risk/Reward Analysis

| Scenario | Price | P&L | Probability Est. |
|----------|-------|-----|-----------------|
| Bull (Target 2) | $XX.XX | +$XXX (+XX.X%) | ~XX% |
| Base (Target 1) | $XX.XX | +$XXX (+X.X%) | ~XX% |
| Stop Out | $XX.XX | -$XXX (-X.X%) | ~XX% |
| Worst Case | $XX.XX | -$XXX (-XX.X%) | ~X% |

**Expected value:** (P_bull × R_bull) + (P_base × R_base) + (P_stop × R_stop) + (P_worst × R_worst) = +X.X%, with the four probabilities adding up to 100%

### 6. Correlation & Portfolio Impact

Assess how this trade interacts with existing positions:
- Correlation with current holdings
- Correlation with the largest holdings, from `get_bars` daily returns (factor exposures are not available from CPZAI)
- Sector concentration after adding this trade, from `list_positions` `sector` where recorded
- Impact on portfolio-level VaR

### 7. Monitoring Plan

Define what to watch after entry:

| Trigger | Action |
|---------|--------|
| Hits Target 1 | Take partial profit (50%), trail stop to breakeven |
| Breaks above $XX | Add to position (scale in) |
| Volume drops below average | Reduce conviction, tighten stop |
| Thesis invalidated by [event] | Exit immediately regardless of P&L |
| 30 days with no movement | Re-evaluate — time stop |

### 8. What Could Go Wrong

Explicitly state the bear case:
- What macro scenario kills this trade?
- What company-specific risk are you underestimating?
- What if the timing is wrong (right idea, wrong entry)?
- Where are the crowded exits if everyone is in the same trade?

### 9. Next Steps

- "Run `/cpzai:backtest` to test this setup historically"
- "Run `/cpzai:options-analysis` to structure this with defined risk"
- "Run `/cpzai:risk-report` to check portfolio impact before entering"
- "Run `/cpzai:equity-research` for deeper fundamental analysis"
