# HackMD output

Apply these rules only when the user says the document will be pasted into HackMD. Otherwise write plain Markdown, or follow the user's example document.

## Heading hierarchy

- Use exactly one level-1 heading (`#`) for the document title.
- Use `##` for major topics, `###` for concepts within a topic, and `####` only when a `###` subsection genuinely needs another layer.
- Never skip a heading level.

## Native TOC

Immediately after the title, add the standalone line `[TOC]`:

```markdown
# Document title

[TOC]

---
```

Do not create a `## TOC` heading, write a TOC list by hand, or calculate heading anchors. HackMD generates the table of contents.

## MathJax

1. Express explicit mathematical relationships (equations, inequalities, functions, sets, probabilities, indexed variables, sums, integrals) with HackMD-compatible MathJax using LaTeX syntax.
2. Use `$...$` for a short expression inside prose, such as `$E=mc^2$`, with no spaces just inside the delimiters.
3. Use `$$...$$` for an expression on its own line or part of a derivation, with the delimiters on separate lines.
4. Keep the source meaning. When a relationship is ambiguous, keep the original wording instead of inventing a formula.
5. Do not convert code, identifiers, shell variables, currency amounts or isolated units into MathJax.

## Code blocks

1. Use triple-backtick fences and add a language identifier whenever it is known (`cpp`, `c`, `python`, `bash`, `powershell`, `json`, `yaml`, `toml`, `markdown`, `mermaid`, `text`).
2. Use `text` for directory trees, conceptual flows and terminal-neutral examples.
3. Close every fence.

## Tags

The final non-empty line is the tags line:

```markdown
###### tags: `Tag1` `Tag2`
```

Use exactly six `#` followed by `tags:`, keep all tags on one line inside inline-code backticks, do not prefix tag names with `#`, do not create a `## TAG` heading, and add nothing after the tags line.

## Validation

When files and Python are available:

1. Save the raw note (without an outer code fence) to a temporary `.md` file.
2. Run `python scripts/validate_hackmd_note.py <note-file>` from this skill directory.
3. Fix every reported error and run the validator again until it passes.

When scripts cannot run, check the raw note manually against [hackmd-style-guide.md](hackmd-style-guide.md) and fix every issue.

## Delivery

After validation, return the complete note inside one outer Markdown code fence so the user can copy it:

- Use `markdown` as the outer fence language.
- Make the outer fence longer than every backtick sequence inside the note (at least four backticks when the note contains triple-backtick blocks).
- The first line inside the fence is the `#` title and the last non-empty line is the tags line.
- Do not add prose before or after the outer fence.
