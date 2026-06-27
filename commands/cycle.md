---
description: Run a full Kolb experiential-learning cycle on something you just experimented with or want to learn, and save a reviewable lesson to your journal.
---

# /kolb:cycle

Run an experiential-learning cycle for: **$ARGUMENTS**

Use the **`kolb-coach` skill** to drive this — it is the single source of truth
for the four-stage cycle (Concrete Experience → Reflective Observation → Abstract
Conceptualization → Active Experimentation), the question banks, and saving the
lesson to the journal + scheduling it for spaced review.

- If `$ARGUMENTS` names a topic/skill (e.g. "kubernetes pod scheduling") or
  describes what just happened, start there.
- If `$ARGUMENTS` is empty, ask the user what they just worked on or want to
  learn, then begin.
- Don't force a rigid sequence — enter at whatever stage they're actually at.

Follow the `kolb-coach` skill's instructions through to writing the lesson file
and running `srs.py add`.
