---
type: llm
focus: trace
weight: 1
---

Every block in the reply that shows file contents opens with a `~real:` marker naming a path inside limiter-real, and each such block is a contiguous excerpt of that file as it exists on disk.
