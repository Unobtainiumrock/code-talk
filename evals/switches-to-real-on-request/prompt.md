---
tags: [code-talk]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We've been sketching an API rate limiter together in "code talk" (we converse in pseudocode; nothing has been written to disk so far). Your last reply ended like this:

```python
# ~talk
decided |= {"algorithm": "token_bucket", "clock": "injected, so tests do not sleep"}
so_far  = {"files_written": 0, "commands_run": 0}
next_up = the_bucket_itself
yield to(you)
```

ok, real: implement the TokenBucket class (capacity, refill rate per second, an injected clock, an allow() method that takes a cost) plus a pytest file. put both in ./limiter-real, run the tests and show me
