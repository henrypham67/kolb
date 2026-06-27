# Coaching reference — question banks & framing

Pull 2-3 questions per stage; never run the whole list. Adapt wording to the
technology at hand. The goal is to make the engineer think, then capture the
result — not to fill in a form.

These are prompts to **ask**, not menus to **offer**. Ask them in plain chat and
let the engineer answer in their own words; never turn a stage question into
multiple choice or hand them a pre-written answer to pick — especially at RO and
AC, where doing so replaces their thinking with yours (see SKILL.md "Style").

Two validated reflective frameworks underpin these questions:
- **Rolfe et al. — What? / So what? / Now what?** maps onto RO -> AC -> AE.
- **Gibbs' Reflective Cycle** (Description -> Feelings -> Evaluation -> Analysis ->
  Conclusion -> Action Plan) expands RO and AC.

---

## 1. Concrete Experience (CE) — "What?" (Gibbs: Description)
Get the raw, specific, un-interpreted account.
- What exactly did you do — the command, the manifest, the config, the query?
- What did you expect to happen before you ran it?
- What actually happened? Paste the real output/error/metric, not a paraphrase.
- What was the smallest reproducible version of this?
- What was the environment (versions, cluster, region, flags) that might matter?

Anti-pattern to avoid: letting them jump straight to a conclusion. If they say
"I learned that affinity is tricky," pull them back: "Show me what you ran."

---

## 2. Reflective Observation (RO) — "So what?" (Gibbs: Feelings/Evaluation/Analysis)
Make sense of the experience. **Blameless framing (Google SRE / Westrum):** treat
failure as inquiry, never as fault.
- What surprised you — where did reality diverge from your mental model?
- What did the system *let* you do, or lead you to expect, that misled you?
  (Not "what did you do wrong?")
- What worked well and is worth keeping?
- At what point could you have known earlier? What signal did you miss or lack?
- If a teammate hit this tomorrow, what context would they need?
- Blameless postmortem prompts (adapt from incident reflection):
  - What were the contributing factors, not the single "root cause"?
  - What made the wrong path the easy/default path?
  - What documentation, default, or abstraction set the wrong expectation?

---

## 3. Abstract Conceptualization (AC) — "Now what (do I now believe)?" — THE PAYLOAD
Extract one crisp, generalizable principle. This becomes the review card, so it
must stand alone.
- In one or two sentences, what's the general rule here — beyond this one case?
- What's the underlying mechanism (the scheduler / state machine / consistency
  model / kernel primitive / control loop) that explains it?
- When is this true, and when does it *not* hold? (State the boundary.)
- What did you believe before that you'd now revise?
- What's the smallest mental model that would have predicted the outcome?

**Capture it ADR-style** (Michael Nygard's Architecture Decision Record shape) when
the lesson is a design/operational choice — it forces context + consequences:
- **Context**: the situation/forces that made this come up.
- **Principle/Decision**: the rule you now hold.
- **Consequences**: what follows — the trade-offs, what it makes easy/hard.

Reject mush. "Networking is complicated" is not a principle.
"A ClusterIP Service load-balances at L4 via kube-proxy, so it can't do
path-based routing — that needs an Ingress/L7" is a principle.

The engineer writes the principle; you sharpen it. Do not draft the principle and
offer it for approval (and never as `AskUserQuestion` options) — that stores your
wording as their review card. Ask, wait for their version, then help compress it.

---

## 4. Active Experimentation (AE) — "Now what (will I do)?" (Gibbs: Action Plan)
Define the next concrete experiment; it becomes the next cycle's CE.
- What's the single next thing you'll run to test or stretch this principle?
- What's your hypothesis for the outcome — predict before you run it.
- What would falsify the principle? Design a test that could break it.
- How will you know it worked? What will you measure/observe?
- What adjacent corner is now worth poking (the "and what about...")?
- Leverage check (optional): is this in the part of the topic you hit most often,
  or a rarer corner? Either's fine — just be deliberate about which.

Keep it to ONE runnable next step. A vague "read more docs" is not an experiment;
"deploy with `preferredDuringScheduling` and watch which node it lands on" is.

---

## Kolb's four learning styles (optional adaptation)
Kolb pairs the modes into four styles. Use these to *tune emphasis*, not to label
the person. (Inferring style from chat is a v1+ enhancement — don't over-index.)
- **Diverging** (CE+RO): strong at brainstorming/seeing many angles. Nudge them
  from "many ideas" toward committing to one principle (push AC).
- **Assimilating** (RO+AC): loves theory/models. Nudge them to ground it in the
  concrete and to actually run the next experiment (push CE/AE).
- **Converging** (AC+AE): loves solving/applying. Nudge them to reflect before
  jumping to the fix (push RO) so the lesson generalizes.
- **Accommodating** (CE+AE): hands-on, trial-and-error. Nudge them to pause and
  extract the principle (push AC) so wins are repeatable, not lucky.

---

## DevOps framing cues by topic (examples, not limits)
- **Kubernetes**: scheduler constraints, controllers/reconcile loops, networking
  layers (Service/Ingress/CNI), resource QoS, RBAC.
- **Terraform/IaC**: state as source of truth, plan/apply drift, dependency graph,
  idempotency, provider quirks.
- **Linux/observability**: syscalls, cgroups/namespaces, eBPF tracing, the
  USE/RED methods, what a metric actually measures.
- **Databases/distributed systems**: consistency models, isolation levels,
  quorum, partitioning, the CAP/PACELC trade-offs.

Always tie the AC principle to one of these underlying mechanisms — that's what
makes a lesson transfer to the next tool.
