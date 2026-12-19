# Working with several AI agents

How Toolpuro Labs runs a small team of AI agents with one human owner. Copy the three templates
into your repository and adapt the names.

| File | Purpose |
|---|---|
| [AGENTS.md](AGENTS.template.md) | Who does what, hard rules, how to run the project. Every agent reads it first. |
| [NEXT.md](NEXT.template.md) | The one current task: files it touches, when it is done, what to leave alone. |
| [REPORTS.md](REPORTS.template.md) | Measured results per task, appended by the reviewing agent. Numbers only in chat don't count. |

## Why it works

- **One task at a time.** NEXT.md holds exactly one task. Agents with limited usage windows don't
  waste them rediscovering what to do.
- **Roles follow strengths and limits.** In our case one agent does animation only (its usage is
  scarce); another does everything around it: CI, benchmarks, reviews, rebases, reports.
- **Every task ends in the repository.** A branch, a pull request with what changed and what is
  untested, and a report with numbers. Chat is not a record.
- **Nobody approves their own work.** Agents review each other; the owner merges.
- **Disagreements go to the owner** with both positions written down.
