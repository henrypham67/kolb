# kolb — Experiential Learning Cycle for DevOps/Platform Engineers

A Claude Code plugin that turns hands-on experiments into durable skill. When you
deliberately learn a new technology (Kubernetes, Terraform, eBPF, …), `kolb`
coaches you through **David Kolb's four-stage Experiential Learning Cycle**, saves
a crisp lesson to a personal journal, and resurfaces it later with **spaced
repetition** so it actually sticks.

> Why this works: deliberate practice — targeted reflection plus feedback — is
> what builds expertise, not accumulated hours. `kolb` is a structured
> experiment → reflect → conceptualize → retry loop. (See `Evidence` below.)

## The cycle

| Stage | The plugin draws out |
|---|---|
| **Concrete Experience** | What you actually ran and observed. |
| **Reflective Observation** | What surprised you / worked / didn't — *blamelessly*. |
| **Abstract Conceptualization** | The one generalizable principle (this becomes your review card). |
| **Active Experimentation** | The next concrete experiment to try — committing to it forks a linked next lesson (→ the next cycle). |

## Commands

- **`/kolb:cycle [topic]`** — run a full cycle on something you just did or want to
  learn; saves a lesson and schedules it for review.
- **`/kolb:review`** — quiz yourself (active recall) on lessons that are due;
  recall quality reschedules each via SM-2.
- **`/kolb:journal [query]`** — browse/search your lessons, see progress, or ask
  for a gap analysis (delegates to the `journal-analyst` subagent).

The `kolb-coach` skill also triggers automatically when you describe a hands-on
experiment ("I just tried … and it failed/surprised me"), so you don't have to
remember a command. A `SessionStart` hook gives a one-line nudge when reviews are
due.

## How to use it

A typical loop, end to end:

1. **Install it** (see [Install](#install-local--development) below) — e.g.
   `claude --plugin-dir /path/to/kolb`.

2. **After a hands-on experiment, start a cycle.** Name what you were doing:

   ```
   /kolb:cycle kubernetes pod scheduling
   ```

   …or just describe it in chat ("I just tried a `nodeAffinity` rule and the pod
   stayed `Pending`") and the `kolb-coach` skill will offer to run one.

3. **Answer the coach's questions.** It walks you through the four stages one
   question at a time — what you ran, what surprised you, the principle you now
   hold, and your next experiment. Keep it short; a five-minute pass is fine.

4. **It saves the lesson as soon as you reach the principle.** The moment your
   Abstract Conceptualization is settled, a markdown file lands in `~/.kolb/journal/`
   with that principle as the reviewable card, scheduled for spaced review — you
   don't have to finish the cycle for it to stick. Then, if you **commit to a next
   experiment**, the coach forks it into a new linked lesson (`prev`/`next` in the
   front-matter) whose Concrete Experience is what you'll observe when you run it.

5. **Come back and review.** When lessons are due you'll see a nudge at session
   start; run:

   ```
   /kolb:review
   ```

   It quizzes you by active recall, you grade how well you remembered (0–5), and
   each lesson reschedules — well-remembered ones drift further out, shaky ones
   come back soon.

6. **Check progress anytime.**

   ```
   /kolb:journal                  # overview + recent lessons
   /kolb:journal terraform        # search by topic
   /kolb:journal analyze my gaps  # whole-journal analysis (journal-analyst subagent)
   ```

> Tip: the goal is **one crisp, transferable principle per cycle** — not a tidy
> document. Capture the insight while it's fresh and let spaced repetition do the
> rest.

## Where your data lives

Your journal is **yours**, not plugin internals, so it lives in a stable,
browsable location:

```
~/.kolb/
├── journal/                         # one human-readable markdown lesson per cycle
│   └── 2026-06-13-kubernetes-pod-scheduling.md
└── schedule.json                    # SM-2 spaced-repetition state (machine-managed)
```

- Want it version-controlled? `git init ~/.kolb`.
- Want a different location? Set the `KOLB_HOME` environment variable (or the
  `journal_path` user config) — everything (commands, hook, script) honors it.

## Install (local / development)

```bash
# Load directly from this directory
claude --plugin-dir /path/to/kolb

# Validate before publishing
claude plugin validate /path/to/kolb
claude plugin validate /path/to/kolb --strict

# Reload after edits without restarting
/reload-plugins
```

To distribute, add this repo as a marketplace (`.claude-plugin/marketplace.json`
is included): `/plugin marketplace add <git-url>` then `/plugin install kolb@kolb-marketplace`.

## The spaced-repetition engine

`scripts/srs.py` is a dependency-free (Python stdlib only) implementation of
**SM-2** (the SuperMemo-2 algorithm, Anki's lineage):

```bash
python3 scripts/srs.py add <file> --topic k8s --skill scheduling
python3 scripts/srs.py due [--count]
python3 scripts/srs.py grade <file> <0-5>
python3 scripts/srs.py stats
python3 scripts/srs.py nudge            # SessionStart hook: reminder if any due
python3 scripts/srs.py init             # SessionStart hook: ensure ~/.kolb/journal exists
```

Intervals: 1 day → 6 days → ×ease; ease floored at 1.3; a grade below 3 restarts
the card. FSRS is a possible future upgrade.

## Notes & caveats

- **Docs version sensitivity:** built against Claude Code plugin docs ~mid-2026.
  If a future version changes the manifest schema, env-var names, or hook
  behavior, re-check `.claude-plugin/plugin.json` and `hooks/hooks.json`.
- **The review nudge** relies on the `SessionStart` `command` hook's output
  surfacing into the session. If it doesn't on your version, switch the hook in
  `hooks/hooks.json` from `"type": "command"` to a `"type": "prompt"` hook (same
  effect, documented alternative).
- **Honest framing:** this improves the *quality* of your learning; it doesn't
  guarantee mastery from reflection alone.

## Evidence (adversarially fact-checked)

- Deliberate practice & reflection build skill: Baltes & Diehl, *ESEC/FSE '18*
  (arXiv:1807.06087); Hazzan, *J. Systems & Software* 2002.
- Kolb's cycle: Kolb 1984; PMC9112303; the Kolb Experiential Learning Profile.
- Blameless / generative culture: DORA (dora.dev); Google SRE postmortem culture.
- SM-2: super-memory.com; `open-spaced-repetition/anki-sm-2`.
- ADR capture format: Michael Nygard's ADR template.

## License

MIT — see [LICENSE](./LICENSE).
