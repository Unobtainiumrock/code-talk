# Example session: a marketplace payments platform

A full code-talk session, the one this skill was distilled from. The user's turns are paraphrased; the replies are as they were given, with one difference: in the original the markers were only introduced at turn three, when the user asked how to tell conversation from implementation. Here every block carries its marker from the start, which is how a session should run. The `~ran` marker came later still, so the convention as stated in turn three names only two modes.

Turns one to five are a mock build, so every block is talk. Turn six shows the switch to real. Its files are in this repository under `examples/payments-sketch/`, and its output block is a real run.

## Contents

- Turn 1: the opening move
- Turn 2: three slices at once, seam first
- Turn 3: "you decide", and "what here is real?"
- Turn 4: "continue"
- Turn 5: recap
- Turn 6: "real"
- What to notice

## Turn 1: the opening move

> **User:** As an experiment, let's talk through pseudocode and small snippets as much as possible. Mock session: we are building a payments platform together. Begin.

```python
# ~talk
session = MockBuild("payments-platform")
assert session.medium == "code" and session.stakes == 0

# my opening move: three things I won't build without
@dataclass(frozen=True)
class Money:
    amount: int            # minor units, never floats
    currency: ISO4217

class Ledger:              # append-only, double-entry
    def post(self, txn: list[Entry]):
        assert sum(e.debit for e in txn) == sum(e.credit for e in txn)
        self.log.append(txn)          # no UPDATE, no DELETE

def charge(req, idempotency_key):
    if (prev := seen(idempotency_key)):
        return prev                   # a retry must never double-charge
    ...
```

```text
# ~talk
PaymentIntent:
  created ──> authorized ──> captured ──> settled
     │             │             │
     └─> failed    └─> voided    └─> refunded (partial | full)
```

```python
# ~talk: branch point, yours to resolve
you.decide({
    "who_are_we":  ["merchant_of_record", "marketplace", "thin_wrapper_over_a_PSP"],
    "first_slice": ["ledger", "charge_api", "webhooks_in"],
    "dialect":     ["python-ish", "ts-ish", "whatever_compiles_in_our_heads"],
})

my_default = ("marketplace", "ledger", "python-ish")   # used if you just say `go`
yield to(you)
```

## Turn 2: three slices at once, seam first

> **User:** We are the marketplace. Do all three slices at the same time. Python.

```python
# ~talk
plan = parallel(ledger, charge_api, webhooks_in)
assert plan.safe_only_if(shared_seam_defined_first)

# the seam: the ONLY writer of intent state and ledger rows
def apply(event: Event, db) -> None:
    with db.transaction():
        if db.events.exists(event.id):        # the PSP redelivers; replay is a no-op
            return
        intent = db.intents.lock(event.intent_id)    # SELECT ... FOR UPDATE
        if not intent.can(event.kind):        # arrived out of order
            return db.events.park(event)      # re-driven after the next transition
        intent.transition(event.kind)
        ledger.post(entries_for(event, intent))
        db.events.record(event.id)
```

```python
# ~talk: slice 1, ledger (marketplace chart of accounts)
ACCOUNTS = {
    "psp_clearing":      ASSET,       # what the PSP owes us
    "seller_payable:*":  LIABILITY,   # what we owe each seller
    "platform_revenue":  REVENUE,     # our take
}

def entries_for(event, intent):
    match event.kind:
        case "captured":
            fee = event.money.pct(take_rate(intent.seller))   # round once
            return [
                Dr("psp_clearing", event.money),
                Cr(f"seller_payable:{intent.seller}", event.money - fee),  # seller gets the remainder
                Cr("platform_revenue", fee),
            ]
        case "refunded":
            return reverse(entries_of(intent, "captured"), upto=event.money)
        case _:
            return []                 # an authorization moves no money
```

```python
# ~talk: slice 2, charge_api
@post("/v1/charges")
def create_charge(req, idempotency_key: Header):
    with idempotent(idempotency_key, body_hash=sha256(req)) as slot:
        if slot.done:
            return slot.response              # same key, different body -> 422
        intent = db.intents.insert(state="created", **req.fields)
        psp.create_payment(intent, idempotency_key=intent.id)   # crash-safe retry downstream
        slot.response = {"id": intent.id, "status": "processing"}
        return slot.response                  # never says "captured"; only apply() can
```

```python
# ~talk: slice 3, webhooks_in
@post("/webhooks/psp")
def psp_webhook(raw: bytes, sig: Header, ts: Header):
    if abs(now() - ts) > 5 * MINUTE:                        return 400   # stale replay
    if not hmac.compare_digest(sig, sign(SECRET, ts, raw)): return 400   # raw bytes, before parsing
    queue.put(parse(raw))        # raises -> 500 -> the PSP retries
    return 200                   # ack fast; a worker calls apply(event)
```

```python
# ~talk: the test that lets all three slices merge
def test_any_order_any_duplicates():
    events = [authorized, captured, captured, refunded_partial]
    for perm in permutations(events):
        db = fresh()
        for e in perm: apply(e, db)
        redrive_parked(db)
        assert ledger.trial_balance(db) == 0
        assert db.intents.one().state == "refunded_partial"
```

```python
# ~talk: branch point, yours
you.decide({
    "payout_timing":       ["on_capture", "T+2_rolling", "on_buyer_confirms_delivery"],
    "refund_after_payout": ["seller_balance_goes_negative", "platform_eats_it", "reserve_holdback"],
})

my_default = ("T+2_rolling", "reserve_holdback")
yield to(you)
```

## Turn 3: "you decide", and "what here is real?"

> **User:** You decide. Also, we need a clear line between you and me conversing in code and real code being implemented. I assume everything so far is conversation. Don't break character to answer.

```python
# ~talk
assert your_assumption is True

so_far = {"files_written": 0, "tools_called": 0, "lines_that_ever_ran": 0}
turn_2 = design_sketch.dressed_as(implementation)    # looked real, wasn't
```

```python
# ~talk: the convention from here on
class Mode(Enum):
    TALK = "# ~talk"            # you and me conversing; never runs, no file
    REAL = "# ~real: <path>"    # exists on disk at <path>, written by a tool call

def mode_of(block) -> Mode:
    return Mode.REAL if block.has_path and block.came_from_tool_call else Mode.TALK

default = Mode.TALK
flip_to_real = lambda: requires(you.say("real"))      # never my call
real_target = you.name_a_dir() or scratch_dir         # not whatever repo we happen to be sitting in

def after_each_real_block():
    report(path, what_ran, verbatim_output)           # no "done" without evidence
```

```python
# ~talk: you said I decide
decided = {"payout_timing": "T+2_rolling", "refund_after_payout": "reserve_holdback"}

rejected = {
    "on_capture":                 "we'd pay sellers before the PSP pays us",
    "on_buyer_confirms_delivery": "needs a delivery signal we haven't built",
    "platform_eats_it":           "sellers get no reason to prevent refunds",
    "negative_balance_only":      "a seller who leaves never repays",
}

def fund_refund(seller, amount):                      # waterfall, in this order
    for source in (seller.unpaid_payable, seller.reserve, seller.future_sales, platform.loss):
        amount -= source.take(upto=amount)
        if amount == 0:
            return
```

```python
# ~talk: what the decision costs the ledger
ACCOUNTS |= {"seller_reserve:*": LIABILITY}
RESERVE_RATE, RESERVE_HOLD, PAYOUT_DELAY = pct(5), 30 * DAY, 2 * DAY    # placeholders

case "captured":
    net  = event.money - fee
    held = net.pct(RESERVE_RATE)
    Cr(f"seller_payable:{seller}", net - held)
    Cr(f"seller_reserve:{seller}", held)              # released to payable after RESERVE_HOLD
```

```python
# ~talk
next_up = payouts_out      # fourth slice: seller_payable -> bank, through the same apply() seam
mode = Mode.TALK           # until you say otherwise
yield to(you)
```

## Turn 4: "continue"

> **User:** Continue.

```python
# ~talk: the seam grows beyond intents
def apply(event, db):
    with db.transaction():
        if db.events.exists(event.id):
            return
        subject = db.lock(event.subject)      # was: intent. now: intent | payout | seller
        ...                                   # rest unchanged
```

```text
# ~talk
Payout:  created ──> submitted ──> paid
                         └───────> failed ──> funds return to seller_payable
```

```python
# ~talk: slice 4, payouts_out
ACCOUNTS |= {"payout_in_transit": LIABILITY}   # left the seller's balance, not yet left ours

case "payout.submitted": [Dr(f"seller_payable:{s}", amt), Cr("payout_in_transit", amt)]
case "payout.paid":      [Dr("payout_in_transit", amt),   Cr("psp_clearing", amt)]
case "payout.failed":    [Dr("payout_in_transit", amt),   Cr(f"seller_payable:{s}", amt)]
case "reserve.released": [Dr(f"seller_reserve:{s}", amt), Cr(f"seller_payable:{s}", amt)]
```

```python
# ~talk
def eligible(seller, now):
    acct = f"seller_payable:{seller}"
    matured = ledger.credits(acct, before=now - PAYOUT_DELAY) - ledger.debits(acct)
    return max(matured, ZERO)     # derived from the ledger each time; no cached balance to drift

def daily_payout_run(day):
    for seller in sellers.where(payouts_enabled=True):        # KYC passed, bank verified
        with db.transaction():
            db.lock(seller)                                   # a racing refund waits here
            amt = eligible(seller, now())
            if amt < MIN_PAYOUT:
                continue
            payout = db.payouts.insert(seller, amt, batch=day, on_conflict=SKIP)   # UNIQUE(seller, batch)
            apply(Event(f"{payout.id}:submitted", "payout.submitted", payout), db)
        psp.send_payout(payout, idempotency_key=payout.id)    # after commit; safe to retry

every(10 * MINUTE, resend_submitted_but_unacked)              # covers a crash between commit and send
```

```python
# ~talk: the test this slice has to pass
@pytest.mark.parametrize("first", ["refund", "payout"])
def test_refund_races_payout(first):
    capture(100_00); advance(PAYOUT_DELAY)       # fee 10_00, payable 85_50, reserve 4_50
    race(daily_payout_run, full_refund, winner=first)

    assert ledger.trial_balance() == 0
    assert buyer.refunded == 100_00                                   # exactly once
    assert sent_to_bank   == {"refund": 0, "payout": 85_50}[first]
    assert seller.debt    == {"refund": 0, "payout": 85_50}[first]    # recovered from future sales
```

```python
# ~talk: decided without asking, since you handed me the pen
decided |= {
    "payout_cadence":          "daily batch, one payout per seller",
    "failed_payout":           "funds return to payable; next batch retries after the seller fixes bank details",
    "refund_reverses_our_fee": True,
    "MIN_PAYOUT":              1_00,     # placeholder
}

open_risk = "psp_clearing is our belief about the PSP; nothing checks the PSP agrees"
next_up   = reconciliation      # diff the PSP settlement report against psp_clearing, line by line
mode      = Mode.TALK
yield to(you)
```

## Turn 5: recap

> **User:** Recap.

```python
# ~talk
session.state() == {
    "decided": {
        "who_are_we":              "marketplace",
        "payout_timing":           "T+2_rolling",
        "refund_after_payout":     "reserve_holdback",
        "payout_cadence":          "daily batch, one payout per seller",
        "failed_payout":           "funds return to payable",
        "refund_reverses_our_fee": True,
    },
    "rejected":   ["on_capture", "on_buyer_confirms_delivery", "platform_eats_it", "negative_balance_only"],
    "open_risk":  ["nothing checks the PSP agrees with psp_clearing"],
    "next_up":    "reconciliation",
    "slices":     ["ledger", "charge_api", "webhooks_in", "payouts_out"],
    "so_far":     {"files_written": 0, "commands_run": 0},     # still all talk
}
yield to(you)
```

## Turn 6: "real"

> **User:** Real: the Money class and its tests, in `examples/payments-sketch`. Nothing else yet.

```python
# ~talk
mode        = Mode.REAL
real_target = "examples/payments-sketch"       # you named it
scope       = ["money.py", "test_money.py"]    # the rest of the design stays talk
```

```python
# ~real: examples/payments-sketch/money.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    """An amount in minor units (cents). Never a float."""

    amount: int
    currency: str

    def __sub__(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError(f"currency mismatch: {self.currency} vs {other.currency}")
        return Money(self.amount - other.amount, self.currency)

    def pct(self, basis_points: int) -> "Money":
        """Take a share, rounding half to even so repeated splits do not drift."""
        quotient, remainder = divmod(self.amount * basis_points, 10_000)
        if remainder * 2 > 10_000 or (remainder * 2 == 10_000 and quotient % 2):
            quotient += 1
        return Money(quotient, self.currency)
```

```python
# ~real: examples/payments-sketch/test_money.py
def test_marketplace_split_adds_up():
    captured = Money(100_00, "USD")
    fee = captured.pct(1_000)            # 10%
    net = captured - fee
    reserve = net.pct(500)               # 5% of what the seller is owed
    payable = net - reserve
    assert (fee.amount, payable.amount, reserve.amount) == (10_00, 85_50, 4_50)
    assert fee.amount + payable.amount + reserve.amount == captured.amount
```

```text
# ~ran: python3 -m pytest -q -p no:cacheprovider examples/payments-sketch
...                                                                      [100%]
3 passed in 0.22s
```

```python
# ~talk
so_far  = {"files_written": 2, "commands_run": 1}
checked = "the 100_00 split from turn 4 (10_00 + 85_50 + 4_50) now holds in a test that ran"
still_talk = ["Ledger", "apply()", "charge_api", "webhooks_in", "payouts_out"]
mode    = Mode.TALK
yield to(you)
```

## What to notice

- **Turn 1 shows a position before it asks anything.** Three sketches and a diagram, then one branch point with a default.
- **Turn 2 defines `apply()` before any slice.** Three slices built at once only fit together because all of them write through one function. The turn ends with the test that would prove it.
- **Turn 3 does not ask again.** Told "you decide", it logs the choice and four rejected options with reasons, then shows what the choice costs: a new account and three constants.
- **Turn 3 answers a question about the session inside the session.** "Is any of this real?" gets `so_far` with zeros and a `Mode` enum, not a paragraph.
- **The numbers reconcile.** `100_00` splits into `10_00`, `85_50` and `4_50` in turn 4, and turn 6 turns that same arithmetic into a test that actually ran.
- **Turn 6 makes two files real and says what is still talk.** The scope is named before writing, the blocks are excerpts of the files, the output is quoted, and the mode goes back to talk.
