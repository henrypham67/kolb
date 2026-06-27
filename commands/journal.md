---
description: Browse, search, or analyze your Kolb learning journal and review progress.
---

# /kolb:journal

First resolve the journal home once and reuse the printed value for Read/Grep/Glob
(those tools don't expand shell variables). In bash, `${CLAUDE_PLUGIN_ROOT}` is
already the plugin's real path, so use it directly for the script.

```bash
echo "HOME_DIR=${KOLB_HOME:-$HOME/.kolb}"
```

Explore the learning journal at `HOME_DIR/journal/`. Interpret `$ARGUMENTS`:

- **Empty** → show an overview: run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/srs.py" stats`, then list recent lessons
  (most recent filenames in `journal/`) with their one-line principle (the
  Abstract Conceptualization section). A lesson whose front-matter has
  `status: planned` is a committed-but-not-yet-run experiment with no principle yet —
  list it as "(planned — not yet run)" rather than inventing a principle.

- **A search term / topic** (e.g. "kubernetes", "terraform state") → find matching
  lessons by filename and content (Grep over `journal/`), and summarize each
  match's principle and next experiment.

- **An analysis request** (e.g. "analyze my journal", "what should I focus on",
  "where are my gaps") → delegate to the **`journal-analyst` subagent**, which
  reads the whole journal in its own context and returns recurring knowledge gaps,
  mastered vs. shaky topics, a "vital few / most-used" leverage read, and suggested
  focus areas. Relay its summary.
  - The analyst grounds its leverage read in the journal's own topic distribution.
    If the journal is **thin** (few lessons / little topic spread), there isn't
    enough signal to tell what the engineer actually uses most — so first ask them
    **one** plain question about their real day-to-day ("what does your week
    actually touch most?"), then pass that context into the `journal-analyst`
    prompt. This keeps the leverage read grounded in their real work rather than a
    guessed-up topic map. (Elicitation happens here, in the main thread — the
    subagent can't talk to the user.)

Paths: read journal files directly with Read/Grep/Glob; run `srs.py` via bash
where `${CLAUDE_PLUGIN_ROOT}` is shell-expanded.
