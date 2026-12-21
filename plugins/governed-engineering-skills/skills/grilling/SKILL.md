---
name: grilling
description: Grill the user about a plan, decision, or idea one question at a time, recording every answer in the change's SPEC before the next question. Use when the user wants to stress-test their thinking, uses any 'grill' trigger phrases, or ask-matt starts a discussion about a change.
---

Interview the user until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Pick the most important question on the frontier and ask only that one.

Format each question like so:

```
❓ **Q<n>** - **<question title>**: <question body>

1. <option>: <its cost>
2. <option>: <its cost>
3. <option>: <its cost>

➡️ <your recommended option>
```

Give at least three options, each with its cost, and put your recommendation first. The user may also answer in their own words.

Follow `spec-governance`: write the question into the SPEC's **Pending Question** before you ask it, and write the answer into **Discussion** and **Decisions** before you ask the next one. Never ask a question the SPEC already answers.

Each answer reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next question.

Finding _facts_ is your job, never the user's. When a question needs a fact from the environment (filesystem, tools, datasheets), look it up yourself, or dispatch a sub-agent with a fresh context window to find it. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, every fact looked up, nothing left silently assumed. Present the whole SPEC once and ask the user to confirm it. Do not change product code until the SPEC is confirmed and the user says 開始執行.
