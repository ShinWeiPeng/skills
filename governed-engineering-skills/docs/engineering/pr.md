## What it does

`pr` writes the commit message a Gerrit reviewer reads: a short subject, a summary, before-and-after evidence, and whether the change is easy to undo. In Gerrit the commit message is the review description, so it carries everything a pull request body would.

## When to reach for it

The agent reaches for it automatically at the end of a delivery, after [code-review](https://aihero.dev/skills-code-review). You can also type `/pr`.

## Common questions

**What does "Undo" mean?**
`easy` when reverting the commit restores the old behaviour; `hard` when the change writes persistent data, changes a protocol or file format, or alters flash layout.

## It's working if

- The reviewer can see what changed and the proof that it works without opening the diff first.
