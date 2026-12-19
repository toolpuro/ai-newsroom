# Lessons from the first weeks

Each entry: what went wrong, why, and the fix. Written for anyone automating content with AI agents.

1. **One giant prompt timed out.** Research, writing and narration in a single agent task ran out of
   time on busy mornings. → Split into stages with saved checkpoints, so a failure costs one stage,
   not the morning.

2. **Graphics drifted from the narration.** Scene timings were estimated from text length. → Anchor
   every graphic to verbatim spoken words and fail the build when an anchor doesn't match exactly.
   The first week this failed builds; then the writer learned to choose unique anchors.

3. **The speech engine read stage directions aloud.** "Story one" was in the script, so the narrator
   said it. → The script field contains only words to be spoken; structure lives in other fields.

4. **Silent downgrades.** A dry run showed metric scenes falling back to plain text because a number
   was written in free text. → Structured fields (`value`, `unit`, `qualifier`) and validation that
   rejects instead of degrading.

5. **Repeating yesterday's news.** → A rolling coverage memory. A follow-up has to say what is new.

6. **An external service moved its audio host overnight.** Narration stopped one morning. → Treat
   every third-party URL as changeable, keep the step's checkpoint so it can resume, and alert a human.

7. **A pull request was merged before its last commits.** Part of a fix never reached production.
   → Check the merged diff, not the branch, and record what reached `main`.

8. **Retries that would have posted twice.** A social post was retried after a timeout. → A marker is
   written before every irreversible action, and a marker without a result is never retried.

9. **Build minutes were burned by waiting.** Release jobs slept until their slot. → Dispatch at
   the slot instead of waiting inside a job. Measure Actions minutes monthly.

10. **Captions broke on odd source names.** Country domains became names like "Com". → Source names
    are written by the editor, not derived from URLs.

11. **Long-form and Shorts compete for attention, in the team too.** → Both formats are first-class
    in every design decision, and every visual change is checked in 16:9 and 9:16.
