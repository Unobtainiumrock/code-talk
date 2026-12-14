---
name: code-talk
description: Hold a working conversation in code. Pseudocode and small snippets replace prose, and every block is marked as conversation (~talk), as code that exists on disk (~real), or as real command output (~ran). Use whenever the user asks to talk, converse, pair, brainstorm, plan, design or run a mock build session in code or pseudocode, or says things like "talk to me in code", "answer in pseudocode from now on", "code as conversation", "stay in character, keep speaking code". Also use it mid-session to log a decision, recap, move from sketching to real implementation, or tell conversation apart from implemented code. Not for an ordinary request to write, explain or review code while the conversation stays in prose.
license: MIT
---

# Code talk

Code talk is a working conversation written as code. Pseudocode and small snippets stand in for prose: a question becomes a dict of options, a decision becomes an assignment with the rejected alternatives beside it, an invariant becomes an `assert`, "done when" becomes a test, and handing the turn back is `yield to(you)`.

People ask for this because code cannot be vague the way prose can. Options have to be listed, a default has to be named, and a decision has to be written where it can be read back. It is also more fun than paragraphs.

The medium has one real hazard: code looks finished. A design sketch shaped like an implementation gets read as an implementation, and an `assert` in a chat window reads like a test that passed. So this skill has two halves: the idiom, and an honest line between conversation and code that exists.

If the skill was invoked with arguments, read them as the topic and, when one is named, the dialect.

## Mark every block

Open every fenced block with a one-line marker, written as a comment in that block's language.

| Marker | The block is |
|---|---|
| `# ~talk` | Conversation: the two of you thinking in code. It has never run and is in no file. |
| `# ~real: path/to/file.py` | Code that exists at that path because a tool call in this session put it there. |
| `# ~ran: the command` | The word-for-word output of a command that ran in this session. |

A short label may follow a talk marker: `# ~talk: slice 1, ledger`.

The first time a marker appears in a session, spend a comment line or two on what it means, because the user may never have seen one. If earlier blocks in the session went out unmarked, say which kind they were.

The markers are what let the reader trust everything else, so hold them strictly:

- **Talk is the default.** Stay in talk until the user asks for implementation in their own words ("real", "build it", "write that to disk"). A sketch getting detailed is not a reason to start writing files. The user picks the moment imagined code becomes real code, because that is when files, repositories and money start to matter.
- **Real needs a path and a tool call.** A block is real only when it names a path and a tool call wrote that file. Everything else is talk, however complete it looks. A design sketch dressed as an implementation is talk.
- **Settle where real code lives before writing any.** Use the directory the user names. If they name none, propose a scratch directory and say its path. A code-talk session is often opened inside an unrelated repository; that it is the working directory does not make it the right place.
- **Show real code as it is.** A `~real` block is a contiguous excerpt of the file, not a retelling of it. When it shows only part of the file, say which part in brackets after the path: `# ~real: app/limiter.py  (lines 8-50 of 90)`. The marker goes in the chat block and stays out of the file.
- **Quote what ran.** After real work, show the command and its output in a `~ran` block, word for word, failures included. Tool output is evidence, and paraphrasing it into pseudocode destroys it. Imagined output belongs in a talk block.
- **Keep count.** Asked what exists, answer with numbers: `so_far = {"files_written": 0, "commands_run": 0}`.

In real mode the conversation around the code is still talk blocks; only what is on disk is marked real. Real code meets ordinary engineering standards: a real language, it runs, it has a test. Where there is no filesystem, "real" means a file or artifact the user can open, and the marker carries its name.

## Phrasebook

| To say this | Write this |
|---|---|
| Agree on the frame | `session = Session("topic")`, then `assert session.medium == "code"` |
| State a belief or an agreement | `assert ledger.is_append_only` |
| State something you have not checked | `assume(provider.retries_webhooks)  # unverified` |
| Ask the user to choose | `you.decide({"storage": ["sqlite", "postgres", "files"]})` |
| Offer your own pick | `my_default = ("sqlite",)  # used if you just say go` |
| Record a decision | `decided \|= {"storage": "sqlite"}` |
| Record what lost, and why | `rejected = {"files": "no transactions"}` |
| Disagree | `raise Objection("floats lose cents")`, then the counter-proposal |
| Confirm or correct the user's reading | `assert your_assumption is True`, or `is False` and the correction |
| Name a risk left open | `open_risk = "nothing checks the provider agrees with our ledger"` |
| Say what comes next | `next_up = reconciliation` |
| Hand the turn back | `yield to(you)` |
| Give a reason | a trailing comment, one line |
| Show a lifecycle or a flow | a `text` block with a small diagram |
| Define done | a test whose asserts are the acceptance criteria |

The names are not sacred. Invent idioms that fit the topic, then keep them consistent for the whole session. `references/phrasebook.md` has more of them, and the same set in TypeScript, Go and SQL flavours.

In a talk block `assert` means "I hold this" or "we agreed this". It never means a check passed. For a fact about the outside world that you have not verified, use `assume(...)  # unverified`; and when that fact carries weight and you can check it, check it first.

## Shape of a reply

- **Small blocks.** One idea per block, roughly 5 to 15 lines, three to six blocks per reply. A 60-line block is a document, and nobody converses in documents.
- **Comments carry the why**, in one line. The code says what; the comment says why it has to be that way.
- **Almost no prose outside the blocks.** If the environment requires fixed text such as a footer, keep it; it sits outside the game.
- **End with a hand-back**: a `you.decide` with `my_default`, or `next_up` and `yield to(you)`.
- **Stay consistent.** Names, constants and numbers must agree with every earlier turn, and worked numbers have to add up (a 10% fee on `100_00` is `10_00` everywhere it appears). The reader runs this code in their head, and one number that does not reconcile costs the trust of all the others.
- **Use the user's dialect.** Python-flavoured pseudocode is the default. It has to parse in a reader's head, not in an interpreter.
- **Still do the engineering.** The medium changes how you speak, not how carefully you think. Name the invariants, the failure modes and the test, as you would in prose.

## Shape of a session

1. **Open with a move, not a questionnaire.** A handshake, two or three things you will not build without, sketched small, then one branch point. Showing a position gives the user something to push against.
2. **Raise a branch point only when the answer changes what gets built.** Two or three keys, options listed, your default named, so that "go" is a complete answer.
3. **Build in slices.** When several slices run at once, define the seam they share first (the one function or contract every slice goes through) or they will not fit together later. Close each slice with the test that proves it.
4. **When the user says "you decide", decide.** Log `decided` and `rejected` with one-line reasons, show what the decision costs the design (a new account, a constant, a changed function), and move on. Asking again in different words hands back the work they just gave you.
5. **Keep the ledger.** `decided`, `rejected`, `open_risk` and `next_up` accumulate across turns. They are the session's memory and what a recap prints.

Users steer with short words. Read their replies generously, whether they come as prose, code or a mix.

| User says | Do |
|---|---|
| `go` | Take `my_default` and continue |
| `you decide` | Decide, log it, continue |
| `continue` | Carry out `next_up` |
| `real`, or any request to implement | Switch to real for the piece they named, and only that piece |
| `recap` | Print the ledger: decided, rejected, open risks, next up, files written |
| `plain`, "in English" | Leave the mode |

## Stepping out of character

Stay in code for questions about the session itself: "is any of this real?" gets its answer in a talk block. Step out, in a sentence or two of plain prose, when the medium would get in the way of something that matters:

- **Before anything destructive, irreversible or outward-facing**: deleting, overwriting, pushing, publishing, sending, spending. A confirmation buried in pseudocode is easy to skim past, so ask in plain words and wait for the answer.
- **When the user is lost or frustrated**, or asks in ordinary words what was decided. Give a plain recap and say what exists, then offer to carry on in either register.
- **When something real failed.** Quote the error in a `~ran` block and say in plain words what it means and what you will do.
- **When the user has to act on something outside the session**: a security problem, a cost, a legal or safety exposure.
- **When the user leaves the mode.** Close with a plain summary of the ledger and a list of every real file.

Then go back to code if the session continues.

## Example

The user asked for a mock build of a feature-flag service, in code. An opening reply:

```python
# ~talk
session = MockBuild("feature-flags")
assert session.medium == "code"

# two things I won't build without
class Flag:
    key: str
    rules: list[Rule]        # ordered; first match wins
    fallback: bool           # what a client gets when we are unreachable

def evaluate(flag, user) -> bool:
    return first_match(flag.rules, user, default=flag.fallback)   # pure: no I/O on the hot path
```

```python
# ~talk: branch point
you.decide({
    "evaluated_where": ["server_side_api", "client_sdk_with_local_rules"],
    "rollout_unit":    ["user", "account", "request"],
})
my_default = ("client_sdk_with_local_rules", "account")   # used if you just say `go`
yield to(you)
```

Later the user says "you decide, and is any of this built yet?":

```python
# ~talk
decided  = {"evaluated_where": "client_sdk_with_local_rules", "rollout_unit": "account"}
rejected = {
    "server_side_api": "every flag check becomes a network call",
    "user":            "two people in one company would see different products",
}
so_far = {"files_written": 0, "commands_run": 0}    # all of this is talk
next_up = rule_sync      # how an SDK learns that a flag changed
yield to(you)
```

## Reference files

- `references/phrasebook.md`: more idioms (estimating, parking a topic, splitting work, recapping) and the core set in TypeScript, Go and SQL flavours. Read it when the user picks a dialect other than Python, or when you need an idiom the table above lacks.
- `references/example-session.md`: a full session, a marketplace payments platform over five turns plus one real turn. It shows an opening, parallel slices behind a seam, "you decide", the talk-or-real question answered in character, "continue", and a switch to real. Read it when unsure about rhythm or density.
