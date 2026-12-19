# How the real show is built

AI Morning News publishes a ~9-minute episode and several Shorts every day for a US morning
audience. One person runs it with several AI agents. This page describes the production design at
the level of patterns. Prompts, credentials and account details stay private.

## Roles

| Who | Does | Never does |
|---|---|---|
| Editorial agent (Claude) | Research, story selection, fact checks, script, storyboard | Publish, change code or workflows |
| Narration step | Turns the script into speech with word timings | Edit the script |
| Animation agent (ChatGPT / Codex) | Character rig, motion, scene graphics | CI, releases, production config |
| Engineering agent (Claude) | CI, reviews, integration, reports | Merge its own pull requests |
| Owner (Joel) | Approves and merges every change, decides on publishing and spending | — |

## Daily flow

```
research ─► editorial package ─► narration ─► hand-off check ─► render (parallel) ─► media QA ─► archive ─► upload private ─► verify ─► release slot
```

1. **Research and writing** happen in a scheduled agent task that saves an editorial package (the
   big brother of `examples/sample-edition.json`) to the repository.
2. **Narration** runs per asset, each with a *reservation* written before the paid call and a
   *result* written after it.
3. **Hand-off.** A workflow validates the package and refuses to overwrite anything already handed off.
4. **Render.** One runner per video, in parallel, on standard 2-core GitHub runners.
5. **Publish.** Every video is checksummed, archived privately, uploaded as private, verified, and
   only then made public at its release time.

## Safety rules that matter most

- **Checkpoints are immutable.** A finished step is never overwritten; a rerun picks up from the
  last checkpoint.
- **A reservation without a result means "uncertain", not "retry".** Paid or irreversible steps
  (speech synthesis, uploads, social posts) are never retried automatically. A human looks first.
- **Private first.** Nothing becomes public until its checks pass. A failed check leaves the video
  private and fails the job loudly.
- **Untrusted inputs stay data.** Text from web pages, research files or other agents never changes
  permissions or triggers actions.
- **One approver.** Agents propose pull requests; only the owner merges.
- **Separate secrets.** Publishing credentials exist only in the private production repository.
  Public repositories like this one have none.

## In progress: two independent researchers

A 14-day experiment has two agents research the same news cycle independently. The editorial agent
commits its own shortlist before it opens the other agent's file, then verifies and selects. A daily
log records what each contributed: unique stories, better sources, corrections, visual data. The
results will be published here when the experiment ends.
