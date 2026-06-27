---
topic: {{TOPIC}}
skill: {{SKILL}}
created: {{DATE}}
tags: [{{TAGS}}]
status: {{STATUS}}
prev: {{PREV}}
next: {{NEXT}}
---

<!-- status: `captured` = has a principle and is scheduled for review; `planned` = a
     committed-but-not-yet-run experiment stub (empty AC, not yet scheduled).
     prev/next: filenames linking this cycle's experiment chain. `prev` is the lesson
     whose Active Experimentation seeded this one; `next` is the lesson this cycle's
     Active Experimentation seeded (empty until you commit to a next experiment). -->

# {{TOPIC}} — {{SKILL}}

## Concrete Experience
<!-- What you actually did and observed. Be specific: the command, the config, the
     output, the error. This is the raw experiment, not yet interpreted. If this cycle
     continues a planned experiment, `prev` points at where it came from. -->
{{CONCRETE_EXPERIENCE}}

## Reflective Observation
<!-- What happened, what surprised you, what worked and what didn't. Stay BLAMELESS:
     ask what the system allowed or led you to expect, not who was at fault. -->
{{REFLECTIVE_OBSERVATION}}

## Abstract Conceptualization
<!-- THE REVIEWABLE PRINCIPLE. The generalizable rule or mental model you now hold.
     Keep it crisp and self-contained — this is the exact text /kolb:review quizzes
     you on, so it must stand on its own without the surrounding story. The lesson is
     saved and scheduled the moment this section is filled. -->
{{PRINCIPLE}}

## Active Experimentation
<!-- The next experiment's *intent and your hypothesis* — what you'll try and what you
     predict. When you commit to running it, this forks a linked lesson (`next`); the
     runnable steps + results live in THAT lesson's Concrete Experience. Don't duplicate
     the recipe here — AE holds the prediction the next CE won't; the `next` link is the
     AE → next-CE bridge. -->
{{NEXT_EXPERIMENT}}
