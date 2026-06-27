---
description: Run a spaced-repetition review of Kolb lessons that are due, quizzing you on each principle and rescheduling by recall quality.
---

# /kolb:review

Run a spaced-repetition review session over the learning journal.

## Steps

0. Resolve the journal home once and reuse the printed value for Read/Edit (those
   tools don't expand shell variables). In bash, `${CLAUDE_PLUGIN_ROOT}` is
   already the plugin's real path, so use it directly for the script.
   ```bash
   echo "HOME_DIR=${KOLB_HOME:-$HOME/.kolb}"
   ```

1. Find what's due:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/srs.py" due
   ```
   If nothing is due, tell the user they're all caught up and stop. Respect
   `$ARGUMENTS` if given as a topic filter (only review lessons whose topic/skill
   matches).

2. For each due lesson, in order:
   - Read the lesson file at `HOME_DIR/journal/<filename>` (the real `HOME_DIR`).
   - **Quiz by active recall**: show the topic/skill and a prompt, but do NOT show
     the Abstract Conceptualization principle yet. Ask the user to recall the
     principle (and ideally the next-experiment idea) from memory, as **free text**.
     Do **not** use the `AskUserQuestion` tool or multiple-choice options here, and
     never show the principle or answer choices before they respond — recognition
     isn't recall, and offering options would void the whole point of the review.
   - When they answer, reveal the stored principle and compare.
   - **Grade the recall.** Assess their free-text answer against the stored
     principle and propose an SM-2 quality grade 0–5:
     - 5 perfect, 4 correct with hesitation, 3 correct but effortful,
     - 2 wrong but familiar, 1 barely recognized, 0 blank.
     State the grade you propose and **let the user override it** before recording.
   - Record it (re-runs the scheduler; `${CLAUDE_PLUGIN_ROOT}` is shell-expanded):
     ```bash
     python3 "${CLAUDE_PLUGIN_ROOT}/scripts/srs.py" grade "<filename>" <quality>
     ```
   - Optionally invite a fresh Active Experimentation step ("one experiment to
     apply this again this week?"). If they give one, you may append it to the
     lesson's Active Experimentation section with the Edit tool.

3. At the end, summarize: how many reviewed, and the next due date
   (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/srs.py" stats`).

Keep it brisk and quiz-like — active recall is the point.
