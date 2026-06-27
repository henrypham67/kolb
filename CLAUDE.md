# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`kolb` is a **Claude Code plugin** that coaches DevOps/Platform/Infrastructure engineers through Kolb's four-stage experiential learning cycle (Concrete Experience → Reflective Observation → Abstract Conceptualization → Active Experimentation), saves each lesson as markdown to a personal journal, and resurfaces lessons for review using
SM-2 spaced repetition. It is markdown + one Python script — there is no
application to build and no external dependencies (Python **stdlib only**).

## Working on the plugin

The deterministic scheduler is the only executable and can be run/tested directly:

```bash
python3 scripts/srs.py add <DATE-topic-skill.md> --topic k8s --skill scheduling
python3 scripts/srs.py due [--count]      # list (or count) lessons due today
python3 scripts/srs.py grade <file> <0-5> # record a review grade, reschedule via SM-2
python3 scripts/srs.py stats              # totals, due now, mastered, by-topic
python3 scripts/srs.py nudge              # one-line reminder if any due (SessionStart hook)
python3 scripts/srs.py init               # ensure ~/.kolb/journal exists (SessionStart hook)
```

Verify a change end-to-end by running `/kolb:cycle <topic>` (creates a lesson in
`~/.kolb/journal/` and tracks it), then `/kolb:review`, and checking
`python3 scripts/srs.py stats`. Override the home dir with `--home` or `$KOLB_HOME`
to avoid touching your real journal while testing.

## Architecture

Four layers, separated deliberately so LLM coaching never does math and the
scheduler never needs the model:

- **Commands** (`commands/{cycle,review,journal}.md`) — thin entry points.
  `cycle` delegates straight to the skill; `review` orchestrates the due→quiz→grade
  loop; `journal` does search/stats or hands off to the `journal-analyst` subagent.
- **Coaching** (`skills/kolb-coach/SKILL.md` + `reference.md`) — the **single source
  of truth** for the four-stage cycle, question banks, and lesson capture. `/kolb:cycle`
  and the auto-trigger both run through this skill; edit cycle behavior here, not in commands.
- **Persistence** (`~/.kolb/`, NOT in the plugin) — `journal/<YYYY-MM-DD>-<topic>-<skill>.md`
  (human-readable lessons) and `schedule.json` (SM-2 state). User-owned and git-friendly.
- **Scheduler** (`scripts/srs.py`) — deterministic SM-2; stdlib only; writes
  `schedule.json` atomically (temp file + `os.replace`). Date/interval math lives
  here on purpose, never in the model.

`templates/lesson.md` has four sections mirroring the cycle; the **Abstract
Conceptualization** section is the reviewable card — the only text `/kolb:review`
quizzes on. Lessons are tagged with a lowercase-kebab `topic` (the technology) and
`skill` (the sub-area), carry a `status` (`captured` once they have a principle;
`planned` for a committed-but-not-yet-run experiment stub), and link via front-matter
`prev`/`next` into experiment chains.

## Conventions that must hold

- **Two path contexts (easy to get wrong).** In skill/command body text,
  `${CLAUDE_PLUGIN_ROOT}` is substituted to the plugin's absolute path and works in
  both bash and Read/Write tool paths. The **journal home is not under the plugin** —
  resolve it once in bash (`echo "HOME_DIR=${KOLB_HOME:-$HOME/.kolb}"`) and reuse the
  printed value for file tools, because Read/Write/Edit/Grep do NOT expand shell
  variables. See `skills/kolb-coach/SKILL.md` "Before you start".
- **Active recall, not recognition.** At the Reflective Observation and Abstract
  Conceptualization stages, never use `AskUserQuestion` or present multiple-choice /
  pre-written options — the user must produce the reflection and the principle in
  their own words (storing your wording as their review card defeats the purpose).
  After they draft it you may help tighten wording. `AskUserQuestion` is fine only
  for closed meta-choices (which stage to start at, confirming topic/skill tags).
- **Capture at AC, fork at AE.** The lesson is written and scheduled (`srs.py add`)
  the moment the AC principle is settled — never wait for AE, so a finished principle
  is never lost. When the user *commits* to a next experiment, AE forks a new linked
  lesson: a `status: planned` stub seeded with that experiment as its Concrete
  Experience, **not** scheduled until its own cycle reaches a principle. The parent's AE
  keeps the *intent + hypothesis* plus the `next` link; the runnable steps live only in
  the child's CE (the `next` link is the AE→next-CE bridge — don't duplicate the recipe).
  Returning to run it completes that stub in place (same filename); it doesn't create a
  fresh file. Logic lives in `skills/kolb-coach/SKILL.md` "Capture".
- **Blameless reflection.** Frame RO around what the system led them to expect
  ("what made that behavior surprising?"), never "what did you do wrong?".
- **Keep scheduling deterministic.** Date math and intervals belong in `srs.py`,
  never in prompt logic. SM-2 grade `q<3` restarts the lesson; `q>=3` advances it.
- **Hooks stay silent and non-blocking.** SessionStart runs `srs.py init` and
  `srs.py nudge`; both must always exit 0 and add no session noise when nothing's due.
