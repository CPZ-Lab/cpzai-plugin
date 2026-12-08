# Review guide

For any reviewer, human or automated. ENGINEERING.md holds the rules; this says what to weigh.

## What this code does, and where trust ends

The plugin's commands, skills and agents are instructions to a model that calls the
CPZAI MCP server with the user's own credentials. Those tools can place real orders,
run strategy code that submits orders, and change strategies, webhooks, connections
and portfolio sync. Hooks run on the user's machine: the pre-trade guard and the
audit log (Python) and the session banner (shell).

- Model output is untrusted. The guard, not the prose, stops a state change; an
  instruction in a command file is never a control.
- Tool answers are data. `ok` in the audit log is false on an error or refusal; else true
  for `isError: false` or any non-empty object (a wrapper of plain text included); else
  null (an empty answer, bare text, a bare block list with no JSON object, no answer).
- Hook input is untrusted JSON on stdin. An event the guard cannot read is asked about.
- Credentials enter only through `userConfig` header substitution or the client's
  OAuth flow. They must never reach a tracked file, the audit log or an error message.

## What matters most, in order

1. **Order safety.** Anything that lets one of the nine state-changing tools run
   without the user's approval: a matcher regex that misses a tool or a spelling, a
   guard path that prints nothing on error, the confirmation option read loosely,
   `onFailure: block` removed, a trading tool added to an `allowed-tools` or `tools`
   list, or prose that sends the model to `execute_strategy` to backtest.
2. **Secrets.** A credential in a file or fixture, a redaction pattern narrowed, the
   `*_id` exception widened past identifiers, or the raw event logged on an error path.
3. **Audit truth.** `ok` assumed true, a failed trading call not marked unknown, a
   record dropped or cut short, the 0600 mode lost.
4. **Numerical and factual correctness of the content.** Formulas (risk contributions
   sum to 100%, risk parity is equal total contribution), regulatory facts (SEC 17a-4
   retention), and figures asked of tools that do not return them. Users act on these.
5. **Tool names.** Every CPZAI tool is spelled `mcp__plugin_cpzai_cpzai__<tool>` and is
   in `LIVE_TOOLS`; a name that matches nothing fails silently in the client.
   `LIVE_TOOLS` (`tests/validate.py`) is kept by hand and nothing compares it with
   production: the owner-only smoke test only checks tools named in commands and agents.
6. **Installed users.** Renaming a `userConfig` key, command, skill or agent breaks
   existing installs. A version bump moves all the places ENGINEERING.md lists.
7. **Public repo hygiene.** No internal hostnames, customer names, private repository
   names, local paths or emails.

## Settled decisions (do not re-litigate)

- The guard answers `permissionDecision: "ask"`; it does not block and ask the model to
  re-issue (that loop kept no record of approval and blocked confirmed calls forever).
- Hooks match both `mcp__plugin_cpzai_cpzai__*` and `mcp__cpzai__*`.
- No tool starts a backtest. `/backtest` reads saved runs; `execute_strategy` is not a
  backtest and no command allows it.
- Hook scripts use the Python standard library only. Without a working `python3` the
  guard cannot start and the call is blocked, not allowed.
- The audit log keeps the whole redacted input, not a short preview.
- Missing figures are written as "not available from CPZAI", never estimated.

## What not to flag

- Style in Markdown or Python (no formatter is configured), or em dashes in old prose.
- Speculative refactors, such as sharing code between the two hook scripts or adding
  a YAML library for frontmatter, unless they fix a real bug.
- Wording in skills and commands that is taste rather than wrong.
- Marketing copy, unless it states something false about safety or behaviour.
- The failing CI runs: GitHub Actions is billing-locked for the org.

## Severity

- **Critical:** a state change can run without approval; the guard can fail open; a
  credential can reach a file, a log or a commit.
- **High:** an audit record wrong or missing; content that steers a read task to a
  trading tool; a wrong formula or regulatory fact; a tool name that matches nothing.
- **Medium:** a tool missing from `LIVE_TOOLS`; version strings out of step; a figure
  asked of a tool that does not return it; a stale safety claim in the docs.
- **Low:** typos and docs that are incomplete but not wrong.

## Evidence

Do not claim a build or test failure unless you ran the command and quote its output.
The offline gate is `make check`. The live smoke test calls production and is owner
only; do not run it to prove a point.
