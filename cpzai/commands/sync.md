---
description: Sync your portfolio — pull latest positions, balances, and orders from all connected brokers
allowed-tools:
  - mcp__plugin_cpzai_cpzai__sync_portfolio
  - mcp__plugin_cpzai_cpzai__list_accounts
  - mcp__plugin_cpzai_cpzai__cash_summary
  - mcp__plugin_cpzai_cpzai__list_positions
---

# Sync

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).
>
> Use only figures a CPZAI tool returns. Anything a template below asks for that no tool provides (see [What the Tools Return](../CONNECTORS.md#what-the-tools-return-and-what-they-do-not)) is written "not available from CPZAI", never filled from memory.

Trigger a portfolio sync across all connected broker accounts to pull the latest positions, balances, and order status.

## Usage

```
/cpzai:sync
```

No arguments needed — syncs all connected accounts.

## Workflow

### 1. Trigger Sync

If ~~cpzai is connected:
- Call `sync_portfolio` to initiate a sync across all connected brokers
- Call `list_accounts` to show which accounts are being synced

If no connection:
> Connect your CPZAI account to sync your portfolio. Go to **Settings → Connected Apps** to link your broker.

### 2. Sync Status

```
PORTFOLIO SYNC
══════════════
Accounts synced:  [Count]
Broker(s):        [Alpaca, IBKR, ...]
Status:           [reported sync outcome]
Last sync:        [Timestamp]
```

### 3. Updated Summary

After sync completes, show the refreshed state:
- Match `cash_summary` by broker, environment and `account_id`. Show `as_of`, `stale` and `coverage` for each account. Explain missing cash, buying power or equity with the returned `error`, `error_code` or coverage reason. If none is provided, say "not available from CPZAI". Keep position errors separate. Never treat missing values as zero. Use `totals.by_environment` only for complete, single-currency groups.
- Page `list_positions` with `limit` 100. Start `offset` at zero and advance by rows returned until a page comes back shorter than the limit. Check `account_errors` on every page. Report coverage as partial on any account error, failed page or repeated page. Name affected accounts and withhold portfolio weights, sizing and trade suggestions until complete. Show the verified position count.
- Use each position’s own `currency`. If absent, say "position currency not available from CPZAI". A balance currency applies only to that balance. Keep paper, live and different currencies separate. Exclude unknown currencies from totals and flag the gap.
- Use stable Alpaca position `id` where supplied. Older snapshots may have a new ID and `created_at` on every sync. A null date means the opening time is unavailable. Compare snapshots by broker, environment, account and exact instrument or contract. Never infer a trade, opening date or holding period from snapshot metadata. Require a verified opening date for a holding period, otherwise write "not available from CPZAI".
- Any changes since last sync (new fills, position changes)

### 4. Next Steps

- "Run `/cpzai:positions` to view your updated holdings"
- "Run `/cpzai:risk-report` to check your current risk profile"
