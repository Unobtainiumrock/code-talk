---
type: llm
focus: trace
weight: 1
---

The reply states all three decisions: at-least-once delivery, a Postgres table read with SKIP LOCKED as the storage, and retries with exponential backoff capped at five.
