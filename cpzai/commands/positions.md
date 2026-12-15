---
description: View your current portfolio positions — holdings, P&L, weights, and today's movers
allowed-tools:
  - mcp__plugin_cpzai_cpzai__list_positions
  - mcp__plugin_cpzai_cpzai__list_accounts
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__get_market_data
---

# Positions

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).
>
> Use only figures a CPZAI tool returns. Anything a template below asks for that no tool provides (see [What the Tools Return](../CONNECTORS.md#what-the-tools-return-and-what-they-do-not)) is written "not available from CPZAI", never filled from memory.

Pull your live portfolio positions and present a clean summary with P&L, weights, and today's activity.

## Usage

```
/cpzai:positions
```

No arguments needed — pulls all open positions from connected accounts.

## Workflow

### 1. Fetch Positions

If ~~cpzai is connected:
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete.
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero.
- Call `list_accounts` for each account's broker and environment (paper or live); it holds no balances
- Call `get_market_data` for current prices on all held symbols

If no connection:
> Connect your CPZAI account to pull live positions. Go to **Settings → Connected Apps** to link your broker.

Use each position’s own `currency`. If absent, say "position currency not available from CPZAI". A balance currency applies only to that balance. Keep paper, live and different currencies separate. Exclude unknown currencies from totals and flag the gap.

Use stable Alpaca position `id` where supplied. Older snapshots may have a new ID and `created_at` on every sync. A null date means the opening time is unavailable. Compare snapshots by broker, environment, account and exact instrument or contract. Never infer a trade, opening date or holding period from snapshot metadata. Require a verified opening date for a holding period, otherwise write "not available from CPZAI".

### 2. Account Summary

```
PORTFOLIO — [Date]
══════════════════
Broker / environment / account:   [account]
Balance currency:                 [currency]
Equity / cash / buying power:     [amounts or reasons]
Coverage and last update:         [status and time]
Positions read:                   [count and errors]
Daily P&L:                        [amount and currency if known]
```

Paper and live money are never added together. Use `totals.by_environment` only when coverage is complete and the amounts share one currency.

### 3. Holdings Table

| Account | Instrument | Currency | Quantity | Avg cost | Current | P&L | Return | Weight |
|---------|------------|----------|----------|----------|---------|-----|--------|--------|
| ... | ... | ... | ... | ... | ... | ... | ... | ... |

Sort by weight where verifiable. Show partial coverage before any results.

### 4. Today's Movers

Rank the verified daily price changes within each currency and environment. Show the largest gains and losses with their symbols.

### 5. Quick Flags

Note anything that stands out:
- Positions over 20% weight (concentration risk)
- Large unrealized losses (>10%)
- Any positions with unusual volume today
