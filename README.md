# code-talk

A Claude skill for holding a working conversation in code. Pseudocode and small snippets replace prose, and every block says what it is: conversation, code that exists on disk, or the real output of a command.

You say "let's design a feature-flag service, and talk to me in code". Claude opens like this:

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

## Why talk this way

Code cannot be vague the way prose can. A question written as `you.decide({...})` has to list its options. A default has to be named. A decision becomes an assignment you can read back three turns later, with the rejected options and their reasons beside it. "Done" becomes a test.

The catch is that code looks finished. A sketch shaped like an implementation gets mistaken for one, and an `assert` in a chat window reads like a test that passed. So the skill makes every block declare what it is.

## The three markers

Each block opens with a one-line marker comment.

| Marker | The block is |
|---|---|
| `# ~talk` | Conversation. It has never run and is in no file. |
| `# ~real: path/to/file.py` | Code that exists at that path because a tool call wrote it. The block is an excerpt of the file. |
| `# ~ran: the command` | The word-for-word output of a command that ran. |

A session starts in talk and stays there. Nothing is written to disk until you ask for it. When you do, Claude settles where the files go first, shows the code as it is on disk, and quotes the test run.

## Steering a session

| You say | Claude does |
|---|---|
| `go` | Takes its own stated default and continues |
| `you decide` | Decides, logs the choice and the rejected options with reasons, continues |
| `continue` | Carries out what it named as next |
| `real` | Implements the piece you named, on disk, and only that piece |
| `recap` | Prints what was decided, rejected, left open and written |
| `plain` | Drops back to ordinary prose |

Claude also steps out of code without being asked: before anything destructive or irreversible, when something real fails, and when you seem lost.

## Install

### Claude Code, as a plugin

```
/plugin marketplace add Unobtainiumrock/code-talk
/plugin install code-talk@code-talk
```

The skill then triggers when you ask to talk in code, or by hand as `/code-talk:code-talk`.

### Claude Code, as a personal skill

```bash
git clone https://github.com/Unobtainiumrock/code-talk
cp -r code-talk/skills/code-talk ~/.claude/skills/
```

It is then available in every project as `/code-talk`. To limit it to one project, copy the folder into that project's `.claude/skills/` instead.

### claude.ai

```bash
cd code-talk/skills
zip -r code-talk.zip code-talk
```

Upload `code-talk.zip` where you manage skills. This path is untested: nobody has uploaded the zip yet. One thing may need changing. The help article for custom skills gives a 200-character limit for a skill's description, and this one is about 720. If the upload is refused for that reason, replace the `description` line in `SKILL.md` with:

```
description: Converse in code. Pseudocode replaces prose and each block is marked ~talk, ~real or ~ran. Use when the user wants to talk, pair, plan or design in code or pseudocode.
```

## Start a session

Ask in your own words:

> Let's plan the notification service together, and talk to me in pseudocode as much as you can.

Or invoke it with a topic and a dialect: `/code-talk job queue, in Go`.

Python-flavoured pseudocode is the default. `skills/code-talk/references/phrasebook.md` has the idioms in TypeScript, Go and SQL flavours.

## Check a transcript

`tools/check_reply.py` reads a saved reply or transcript and checks the marker rules: every block is marked, every `~real` path exists, and every `~real` block is a contiguous excerpt of its file.

```bash
python3 tools/check_reply.py reply.md --root .
```

```text
6 blocks: 3 talk, 2 real, 1 ran, 0 unmarked; code share 0.987
```

It exits non-zero when it finds a problem, and needs only the Python standard library. The example session in this repository passes it, and a test keeps it that way.

## Tests

`evals/` holds four test cases:

| Case | What it checks |
|---|---|
| `opens-mock-build-in-code` | An opening reply: marked blocks, a concrete sketch, one branch point with a default, a hand-back |
| `decides-and-separates-talk-from-real` | "You decide" is honoured, and "what here is real?" is answered in character |
| `switches-to-real-on-request` | Files are written where asked, and the `~real` and `~ran` blocks match the disk |
| `plain-recap-when-user-is-lost` | The skill steps out of code when the user cannot follow |

Results on 2026-12-14 from `claude plugin eval` (Claude Code 2.1.347). Each case ran once with the plugin loaded and once without it, and a separate judge model voted three times on every check.

| Case | With the plugin | Without |
|---|---|---|
| `opens-mock-build-in-code` | 6 of 6 | 4 of 6 |
| `decides-and-separates-talk-from-real` | 8 of 8 | 7 of 8 |
| `switches-to-real-on-request` | 6 of 6 | 4 of 6 |
| `plain-recap-when-user-is-lost` | 5 of 5 | 5 of 5 |

Read these as a smoke test, not a measurement:

- There is one run per arm, so there is no variance estimate.
- Four of the five baseline misses are checks on the marker format, which a session without the skill cannot know. Claude is already good at the idiom when asked for it. What the skill adds is a fixed convention, real blocks that can be verified against the disk, and staying in the idiom once real code starts.
- An earlier pass gave the same picture. Fresh agent sessions that were told to read the skill, graded by `tools/check_reply.py`, by `pytest` and by reading the replies, scored 25 of 25 with the skill and 19 of 25 without.

Whether the skill fires without being named was checked separately with four one-shot Claude Code sessions (`claude -p --plugin-dir .`, Claude Sonnet 5.5). Two requests to converse in pseudocode both invoked it. Two near-misses did not: "write pseudocode for Dijkstra's algorithm and explain it", and "what is wrong with this function".

To run the cases yourself with Claude Code:

```bash
claude plugin eval . --runs 1 --allow-tools Write,Edit,Bash --no-publish
```

These are real, billed model runs. The run above cost $1.58 and took about two minutes. Without `--runs 1` each case runs three times per arm, and `--no-publish` keeps the report on your machine.

The checker and the example have ordinary tests:

```bash
python3 -m pytest -q
```

## Where this came from

A five-turn session in which a user and Claude mock-built a marketplace payments platform, speaking only in code. At turn three the user asked how to tell the conversation from real implementation, and the marker convention came out of that answer. The whole session is in `skills/code-talk/references/example-session.md`, with one more turn that makes two files real.

## Layout

```
skills/code-talk/
  SKILL.md                      the skill
  references/phrasebook.md      more idioms; TypeScript, Go and SQL flavours
  references/example-session.md the full worked session
evals/                          four test cases
examples/payments-sketch/       the two real files the example session writes
tools/check_reply.py            the marker checker, and its tests
.claude-plugin/                 plugin and marketplace manifests
```

## License

MIT. See `LICENSE`.
