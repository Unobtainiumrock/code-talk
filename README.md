<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" width="72" height="72" alt="">
</picture>

# code-talk

**Talk to Claude in code.**

A Claude skill that swaps prose for pseudocode, and marks every block as<br>
conversation, code on disk, or output that really ran.

[![CI](https://github.com/Unobtainiumrock/code-talk/actions/workflows/ci.yml/badge.svg)](https://github.com/Unobtainiumrock/code-talk/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Unobtainiumrock/code-talk?color=8957e5)](https://github.com/Unobtainiumrock/code-talk/releases/latest)
[![License](https://img.shields.io/github/license/Unobtainiumrock/code-talk?color=2da44e)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-555?logo=claude&logoColor=white)](#install)

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="860" alt="A code-talk session. A block marked ~talk logs a decision. After the user says real, a block marked ~real shows a file on disk and a block marked ~ran quotes the test run.">
</picture>

</div>

## Why

Code cannot be vague the way prose can. A question written as `you.decide({...})` has to list its options. A decision becomes an assignment you can read back three turns later, with the rejected options beside it. "Done" becomes a test.

The catch is that code looks finished, so a sketch gets mistaken for an implementation. code-talk makes every block declare what it is.

| Marker | The block is |
|---|---|
| `# ~talk` | Conversation. It has never run and is in no file. |
| `# ~real: path/to/file.py` | Code on disk at that path, shown as an excerpt of the file. |
| `# ~ran: the command` | The output of a command that ran, word for word. |

## Install

In Claude Code:

```
/plugin marketplace add Unobtainiumrock/code-talk
/plugin install code-talk@code-talk
```

<details>
<summary>Other ways to install</summary>

<br>

**As a personal skill**, available in every project as `/code-talk`:

```bash
git clone https://github.com/Unobtainiumrock/code-talk
cp -r code-talk/skills/code-talk ~/.claude/skills/
```

**On claude.ai**, download [`code-talk.zip`](https://github.com/Unobtainiumrock/code-talk/releases/latest/download/code-talk.zip) and upload it where you manage skills. This path is untested. The help article for custom skills gives a 200-character limit for a description and this one is about 720, so if the upload is refused, replace the `description` line in `SKILL.md` with:

```
description: Converse in code. Pseudocode replaces prose and each block is marked ~talk, ~real or ~ran. Use when the user wants to talk, pair, plan or design in code or pseudocode.
```

</details>

## Quick start

Ask in your own words, or run `/code-talk:code-talk feature flags, in Go`.

> Let's design a feature-flag service together, and talk to me in pseudocode.

Claude opens with a position and one question:

```python
# ~talk
session = MockBuild("feature-flags")
assert session.medium == "code"

class Flag:
    key: str
    rules: list[Rule]        # ordered; first match wins
    fallback: bool           # what a client gets when we are unreachable

you.decide({
    "evaluated_where": ["server_side_api", "client_sdk_with_local_rules"],
    "rollout_unit":    ["user", "account", "request"],
})
my_default = ("client_sdk_with_local_rules", "account")   # used if you just say `go`
yield to(you)
```

Then steer with one word:

| You say | Claude does |
|---|---|
| `go` | Takes its own stated default and continues |
| `you decide` | Decides, logs the choice and the rejected options with reasons |
| `continue` | Carries out what it named as next |
| `real` | Writes the piece you named to disk, and only that piece |
| `recap` | Prints what was decided, rejected, left open and written |
| `plain` | Drops back to ordinary prose |

## How a session moves

```mermaid
flowchart LR
    talk["~talk<br>sketch, decide, log"]
    real["~real<br>write the files"]
    ran["~ran<br>quote the run"]
    talk -- "you say real" --> real
    real --> ran
    ran -- "back to sketching" --> talk
    style talk stroke:#8957e5,stroke-width:2px,stroke-dasharray:5 4
    style real stroke:#2da44e,stroke-width:2px
    style ran stroke:#bf8700,stroke-width:2px
```

A session starts in talk and stays there until you ask for something real. Claude settles where the files go before writing any, shows the code as it is on disk, and quotes the test run.

It steps out of code without being asked before anything destructive, when something real fails, and when you seem lost.

## Check a transcript

`tools/check_reply.py` reads a saved reply and checks the rules: every block is marked, every `~real` path exists, and every `~real` block is a contiguous excerpt of its file.

```console
$ python3 tools/check_reply.py skills/code-talk/references/example-session.md --root .
26 blocks: 23 talk, 2 real, 1 ran, 0 unmarked; code share 0.784
```

It needs only the Python standard library and exits non-zero on a problem.

## Evals

Four cases in `evals/`, run on 2026-12-14 with `claude plugin eval`. Each ran once with the plugin and once without, and a separate judge model voted on every check.

| Case | With | Without |
|---|---|---|
| Opens a mock build in code | 6 of 6 | 4 of 6 |
| Decides, and separates talk from real | 8 of 8 | 7 of 8 |
| Switches to real on request | 6 of 6 | 4 of 6 |
| Gives a plain recap when the user is lost | 5 of 5 | 5 of 5 |

This is a smoke test: one run per arm, and four of the five baseline misses are checks on the marker format, which a session without the skill cannot know. Claude is already good at the idiom when asked. The skill adds a fixed convention, real blocks you can verify against the disk, and staying in the idiom once real code starts.

The skill also has to fire without being named. In four one-shot sessions on Claude Sonnet 5.5, two requests to converse in pseudocode invoked it and two near-misses did not.

<details>
<summary>Run them yourself</summary>

<br>

```bash
claude plugin eval . --runs 1 --allow-tools Write,Edit,Bash --no-publish
python3 -m pytest -q
```

The first command makes real, billed model runs. One pass over the four cases cost $1.58 and took about two minutes. Without `--runs 1` each case runs three times per arm, and `--no-publish` keeps the report on your machine.

</details>

## Learn more

- [`SKILL.md`](skills/code-talk/SKILL.md): the skill itself
- [Phrasebook](skills/code-talk/references/phrasebook.md): more idioms, and TypeScript, Go and SQL flavours
- [Example session](skills/code-talk/references/example-session.md): a marketplace payments platform, built over six turns. This skill was distilled from it.

## License

[MIT](LICENSE)
