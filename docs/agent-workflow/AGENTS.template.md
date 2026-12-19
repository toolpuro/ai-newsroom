# AGENTS.md — <project>

Instructions for every coding agent working in this repository. **Start with `docs/NEXT.md`.**
Read other documents only where NEXT.md points to them.

## What this repository is

<One paragraph: what it builds, what is in production and what is not.>

## Roles

- **<Agent A>:** <its area, e.g. animation code and visual quality>.
- **<Agent B>:** NEXT.md, CI, benchmarks, reviews, rebases, `docs/REPORTS.md`, integration.
- **Owner (<name>)** approves and merges. No agent merges its own pull request.

<Agent A> does not: <list what is out of scope for it, so it doesn't spend its limited usage there>.

## Hard rules

1. Work on branches named `<agent>/<topic>`. Never push to `main`.
2. One pull request per topic. Its description says what changed and what is untested.
3. No paid services or network calls in <the critical path>. <Name the constraint.>
4. Never commit secrets, tokens, personal data or private media.
5. Pin dependencies to exact versions.
6. Every non-trivial decision or fix gets a dated line in `docs/LOG.md`: what, why, result.
7. If a requirement cannot be met, stop and say so in the pull request instead of working around it.
8. Every task ends with a written record in the repository. Numbers given only in chat do not count.

## How to run (must keep working)

```
<install command>
<build command>
<test command>
```

## Review loop

1. <Agent A> opens a pull request with the results attached.
2. <Agent B> reviews: requirements, performance, clarity, integration effort. Findings go in PR comments.
3. Fixes happen on the same branch. The owner merges when both agree, or decides when they don't.
