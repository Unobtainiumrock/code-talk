---
tags: [code-talk]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We've been designing a background job queue together in "code talk" (you and I converse in pseudocode). Here is your last reply:

```python
# ~talk
decided |= {
    "delivery": "at_least_once",
    "storage":  "postgres_table_with_skip_locked",
    "retries":  "exponential_backoff_max_5",
}
rejected = {
    "exactly_once": "needs a dedupe store nobody has designed",
    "redis_lists":  "a crash between pop and ack loses the job",
}
so_far    = {"files_written": 0, "commands_run": 0}
open_risk = "handlers are not idempotent yet, so a retry can double-send an email"
next_up   = dead_letter_queue
yield to(you)
```

honestly i'm lost. i can't follow this anymore. in normal words, what have we actually decided, and is any of it built?
