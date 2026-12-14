# Phrasebook

More idioms than the table in `SKILL.md`, then the core set in other dialects. Everything here is a suggestion. The rule that matters is consistency: once a session uses an idiom, it keeps that spelling.

## Contents

- More idioms (Python flavour)
- TypeScript flavour
- Go flavour
- SQL flavour
- Markers in each comment syntax

## More idioms (Python flavour)

| To say this | Write this |
|---|---|
| Estimate | `eta = turns(2)  # one for the schema, one for the test` |
| Park a topic for later | `parked.append("multi-currency")  # not needed for the first slice` |
| Split work into slices | `plan = parallel(ledger, api, webhooks)` |
| Say a plan has a precondition | `assert plan.safe_only_if(seam_defined_first)` |
| Mark a placeholder value | `RESERVE_RATE = pct(5)  # placeholder` |
| Ask a yes/no question | `you.confirm("refunds reverse our fee too?")` |
| Ask for a missing fact | `need(you.tell("which provider?"))` |
| Admit you do not know | `unknown = "how the provider orders retries"  # would change the dedupe key` |
| Note what a decision costs | `ACCOUNTS \|= {"seller_reserve:*": LIABILITY}  # the price of holding a reserve` |
| Change your mind | `decided["cadence"] = "weekly"  # was daily; fees dominate small daily payouts` |
| Recap | `session.state()` followed by the ledger printed as dicts |
| Close the session | `session.close(summary=plain_prose)` and then actually write the plain prose |

Worked numbers deserve a comment that shows the arithmetic, because the reader will check it:

```python
# ~talk
capture(100_00)          # fee 10_00, seller payable 85_50, reserve 4_50
assert 10_00 + 85_50 + 4_50 == 100_00
```

A state machine or a flow reads best as a diagram in a `text` block:

```text
# ~talk
Payout:  created ──> submitted ──> paid
                         └───────> failed ──> funds return to the seller's balance
```

## TypeScript flavour

```ts
// ~talk
const session = new Session("search-index");
assert(session.medium === "code");

you.decide({
  ranking: ["bm25", "embeddings", "hybrid"],
  freshness: ["nightly_rebuild", "incremental"],
});
const myDefault = ["hybrid", "incremental"] as const;   // used if you just say `go`

decided = { ...decided, ranking: "hybrid" };
rejected.embeddings = "exact part numbers must match exactly";
const openRisk = "nothing measures recall yet";
const nextUp = incrementalIndexer;
await handBack(you);
```

## Go flavour

```go
// ~talk
session := NewSession("job-runner")
assert(session.Medium == "code")

you.Decide(map[string][]string{
	"delivery": {"at_least_once", "exactly_once"},
	"backoff":  {"fixed", "exponential_with_jitter"},
})
myDefault := []string{"at_least_once", "exponential_with_jitter"} // used if you just say `go`

decided["delivery"] = "at_least_once"
rejected["exactly_once"] = "needs a dedupe store we have not designed"
openRisk := "handlers are not idempotent yet"
nextUp := deadLetterQueue
return yieldTo(you)
```

## SQL flavour

Useful when the session is about data modelling and the user thinks in tables.

```sql
-- ~talk
CREATE TABLE decided  (key text PRIMARY KEY, value text, why text);
CREATE TABLE rejected (key text, value text, why text);

-- branch point: answer by naming a row, or say `go` for the default
SELECT * FROM (VALUES
  ('grain', 'one row per order'),
  ('grain', 'one row per order line')      -- my default
) AS options(key, value);

INSERT INTO decided  VALUES ('grain', 'one row per order line', 'refunds happen per line');
INSERT INTO rejected VALUES ('grain', 'one row per order', 'a partial refund has nowhere to go');
```

## Markers in each comment syntax

The marker is always the first line of the block, in that block's own comment syntax.

| Language | Talk | Real | Ran |
|---|---|---|---|
| Python, Ruby, shell, YAML, `text` | `# ~talk` | `# ~real: app/money.py` | `# ~ran: pytest -q` |
| TypeScript, JavaScript, Go, Rust, Java, C | `// ~talk` | `// ~real: src/money.ts` | `// ~ran: npm test` |
| SQL, Lua, Haskell | `-- ~talk` | `-- ~real: db/schema.sql` | `-- ~ran: psql -f schema.sql` |
| HTML, Markdown | `<!-- ~talk -->` | `<!-- ~real: index.html -->` | `<!-- ~ran: make build -->` |
