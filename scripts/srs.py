#!/usr/bin/env python3
"""srs.py — deterministic SM-2 spaced-repetition scheduler for the `kolb` plugin.

Keeps date math and interval scheduling out of the LLM, where they would be
unreliable. Pure Python standard library — no pip install, no PEP 668 venv pain.

State lives in <home>/schedule.json (default home: $KOLB_HOME or ~/.kolb):

    {
      "lessons": {
        "2026-06-13-kubernetes-pod-scheduling.md": {
          "ease": 2.5, "interval": 0, "reps": 0,
          "due": "2026-06-13", "last_review": null,
          "topic": "kubernetes", "skill": "pod-scheduling"
        }
      }
    }

SM-2 (SuperMemo 2, super-memory.com/english/ol/sm2.htm):
  I(1)=1, I(2)=6, I(n)=round(I(n-1)*EF) for n>2
  EF' = EF + (0.1 - (5-q)*(0.08 + (5-q)*0.02)), floored at 1.3
  q < 3  -> restart repetitions (interval=1, reps=0), EF unchanged

Subcommands: add, due, grade, stats, nudge. All tolerate a missing schedule.json
(fresh install -> empty state; `due`/`nudge` report 0).
"""

import argparse
import datetime
import json
import os
import sys
import tempfile

DEFAULT_EASE = 2.5
MIN_EASE = 1.3
MASTERED_INTERVAL_DAYS = 21  # an interval >= 3 weeks counts as "mastered"


# ---------- paths & persistence -------------------------------------------------

def resolve_home(home_arg):
    home = home_arg or os.environ.get("KOLB_HOME") or "~/.kolb"
    return os.path.abspath(os.path.expanduser(home))


def schedule_path(home):
    return os.path.join(home, "schedule.json")


def journal_dir(home):
    return os.path.join(home, "journal")


def load_state(home):
    path = schedule_path(home)
    if not os.path.exists(path):
        return {"lessons": {}}
    try:
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        sys.stderr.write(f"srs: could not read {path}: {exc}\n")
        return {"lessons": {}}
    state.setdefault("lessons", {})
    return state


def save_state(home, state):
    os.makedirs(home, exist_ok=True)
    path = schedule_path(home)
    fd, tmp = tempfile.mkstemp(dir=home, prefix=".schedule.", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)  # atomic
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


# ---------- date helpers --------------------------------------------------------

def today():
    return datetime.date.today()


def iso(d):
    return d.isoformat()


def parse_date(s):
    try:
        return datetime.date.fromisoformat(s)
    except (ValueError, TypeError):
        return today()


def add_days(d, n):
    return d + datetime.timedelta(days=int(n))


# ---------- SM-2 ----------------------------------------------------------------

def sm2(ease, interval, reps, quality):
    """Return (ease, interval_days, reps) after a review graded `quality` (0-5)."""
    if quality < 3:
        # Lapse: restart the repetition schedule, keep the easiness factor.
        return ease, 1, 0
    if reps <= 0:
        interval = 1
    elif reps == 1:
        interval = 6
    else:
        interval = int(round(interval * ease))
    reps += 1
    ease = ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if ease < MIN_EASE:
        ease = MIN_EASE
    return round(ease, 4), max(1, interval), reps


# ---------- lesson key ----------------------------------------------------------

def lesson_key(lessonfile):
    """Stable key = the file's basename, so callers may pass a path or a name."""
    return os.path.basename(lessonfile.rstrip("/"))


def due_keys(state, on=None):
    on = on or today()
    out = []
    for key, rec in state["lessons"].items():
        if parse_date(rec.get("due", iso(on))) <= on:
            out.append(key)
    out.sort(key=lambda k: state["lessons"][k].get("due", ""))
    return out


# ---------- subcommands ---------------------------------------------------------

def cmd_add(args):
    home = resolve_home(args.home)
    state = load_state(home)
    key = lesson_key(args.lessonfile)
    if key in state["lessons"] and not args.force:
        print(f"already tracked: {key}")
        return 0
    state["lessons"][key] = {
        "ease": DEFAULT_EASE,
        "interval": 0,
        "reps": 0,
        "due": iso(today()),
        "last_review": None,
        "topic": args.topic or "",
        "skill": args.skill or "",
    }
    save_state(home, state)
    print(f"tracked: {key} (due {iso(today())})")
    return 0


def cmd_due(args):
    home = resolve_home(args.home)
    state = load_state(home)
    keys = due_keys(state)
    if args.count:
        print(len(keys))
        return 0
    if not keys:
        print("No lessons due. 🎉")
        return 0
    for key in keys:
        rec = state["lessons"][key]
        label = "/".join(p for p in (rec.get("topic"), rec.get("skill")) if p)
        print(f"{key}\t{label}\tdue {rec.get('due')}")
    return 0


def cmd_grade(args):
    home = resolve_home(args.home)
    state = load_state(home)
    key = lesson_key(args.lessonfile)
    rec = state["lessons"].get(key)
    if rec is None:
        sys.stderr.write(f"srs: not tracked: {key} (run `add` first)\n")
        return 1
    if not 0 <= args.quality <= 5:
        sys.stderr.write("srs: quality must be 0-5\n")
        return 1
    ease, interval, reps = sm2(
        rec.get("ease", DEFAULT_EASE),
        rec.get("interval", 0),
        rec.get("reps", 0),
        args.quality,
    )
    due = add_days(today(), interval)
    rec.update(
        ease=ease,
        interval=interval,
        reps=reps,
        due=iso(due),
        last_review=iso(today()),
    )
    save_state(home, state)
    print(f"graded {key} q={args.quality} -> next review {iso(due)} (in {interval}d, ease {ease})")
    return 0


def cmd_stats(args):
    home = resolve_home(args.home)
    state = load_state(home)
    lessons = state["lessons"]
    total = len(lessons)
    due = len(due_keys(state))
    mastered = sum(1 for r in lessons.values() if r.get("interval", 0) >= MASTERED_INTERVAL_DAYS)
    topics = {}
    for r in lessons.values():
        t = r.get("topic") or "(untagged)"
        topics[t] = topics.get(t, 0) + 1
    print(f"lessons:   {total}")
    print(f"due now:   {due}")
    print(f"mastered:  {mastered}  (interval >= {MASTERED_INTERVAL_DAYS}d)")
    if topics:
        print("by topic:")
        for t in sorted(topics, key=lambda k: (-topics[k], k)):
            print(f"  {topics[t]:>3}  {t}")
    return 0


def cmd_init(args):
    """Ensure the journal home and journal/ subdir exist. Idempotent.

    Run by the SessionStart hook so the directory is always present and the
    commands/skill never have to check or create it. Prints only to stderr so it
    adds no noise to a session; always exits 0.
    """
    home = resolve_home(args.home)
    os.makedirs(journal_dir(home), exist_ok=True)
    sys.stderr.write(f"srs: journal ready at {journal_dir(home)}\n")
    return 0


def cmd_nudge(args):
    """Print a one-line reminder iff lessons are due; silent otherwise.

    Used by the SessionStart hook. Always exits 0 so it never blocks a session.
    """
    home = resolve_home(args.home)
    state = load_state(home)
    n = len(due_keys(state))
    if n > 0:
        plural = "lesson" if n == 1 else "lessons"
        print(f"📚 {n} Kolb {plural} due for review — run /kolb:review")
    return 0


# ---------- CLI -----------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(prog="srs.py", description=__doc__)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--home", help="kolb home dir (default: $KOLB_HOME or ~/.kolb)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", parents=[common], help="start tracking a lesson")
    p_add.add_argument("lessonfile")
    p_add.add_argument("--topic", default="")
    p_add.add_argument("--skill", default="")
    p_add.add_argument("--force", action="store_true", help="re-initialize if already tracked")
    p_add.set_defaults(func=cmd_add)

    p_due = sub.add_parser("due", parents=[common], help="list (or count) due lessons")
    p_due.add_argument("--count", action="store_true", help="print only the count")
    p_due.set_defaults(func=cmd_due)

    p_grade = sub.add_parser("grade", parents=[common], help="record a review grade (0-5)")
    p_grade.add_argument("lessonfile")
    p_grade.add_argument("quality", type=int)
    p_grade.set_defaults(func=cmd_grade)

    p_stats = sub.add_parser("stats", parents=[common], help="progress overview")
    p_stats.set_defaults(func=cmd_stats)

    p_nudge = sub.add_parser("nudge", parents=[common], help="one-line reminder if any due")
    p_nudge.set_defaults(func=cmd_nudge)

    p_init = sub.add_parser("init", parents=[common], help="ensure the journal dirs exist")
    p_init.set_defaults(func=cmd_init)

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
