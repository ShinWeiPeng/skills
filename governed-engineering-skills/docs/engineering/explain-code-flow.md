## What it does

`explain-code-flow` helps you get familiar with code you did not write, one reading level at a time: the whole project, one flow, one function, one branch. It defaults to Traditional Chinese and links every claim to a file and line.

It works on any project. It reads the code itself; architecture documents help when they exist, but none are required.

## When to reach for it

The agent reaches for it automatically whenever the question is about understanding code, even a plain "what does this do?". When you want to change, debug or review code, [tdd](https://aihero.dev/skills-tdd), [diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs) or [code-review](https://aihero.dev/skills-code-review) leads instead.

## Common questions

**Why does it stop after one level?**
So you choose where to go next. Each answer ends with the flows, modules and symbols you can pick for the next level.

## It's working if

- Each answer ends with a short navigation block telling you where you are and what to read next.
- Claims are marked `已確認`, `推論` or `待確認`, and every file claim has a link.
