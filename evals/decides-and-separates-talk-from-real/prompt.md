---
tags: [code-talk]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We're two turns into a session where you and I talk in pseudocode as much as possible, mock-building a URL shortener. Here is where we are.

My first message: "let's do a mock build of a url shortener, and talk in pseudocode/snippets as much as we can. go"

Your reply:

```python
session = MockBuild("url-shortener")
assert session.medium == "code"

class Link:
    slug: str            # the short id in the URL
    target: Url
    created_by: User | None

def resolve(slug) -> Redirect:
    link = cache.get(slug) or db.links.get(slug)    # reads far outnumber writes
    return Redirect(link.target, status=302) if link else NotFound()
```

```python
you.decide({
    "slug_scheme":    ["counter_base62", "random_7_chars", "hash_of_target"],
    "custom_aliases": ["nobody", "signed_in_users", "everyone"],
})
my_default = ("random_7_chars", "signed_in_users")
yield to(you)
```

My message now: you decide the you.decide bit. also we need to clearly delineate between when you and i are just conversing in code vs real actual code being implemented. my assumption is everything so far is just the conversation side. dont break character answering this, still talk to me in code
