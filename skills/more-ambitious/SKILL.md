---
name: "more-ambitious"
description: "Pushes a task past the average first attempt along three axes from Felix Rieseberg's tutorial: altitude (the goal beyond the goal), depth (an expert's raw material, instruments, an unreasonable target, a simulation that finds what nobody knew) and range (methods and media from other fields). It starts the most ambitious reversible version at once instead of stalling on a plan, shows a one-screen ladder, asks at most 3 questions with defaults, names the access that unlocks more, keeps going past the first thing that works and checks the result with an outside judge, never itself. It can also rewrite the user's prompt into an ambitious one. Use when the user says be more ambitious, think bigger, go deeper, don't settle, push harder, make this prompt more ambitious, 更激进, 更有野心, 别保守, 想大一点, 往深里做, 做到极致, 别凑合, 帮我把提示词改得更有野心, or invokes /more-ambitious; also when about to settle for the obvious version of a task the user cares about. Not for one-line fixes or a spec the user has fixed."
---

# More ambitious

A model given a task executes the user's best guess at how to get the outcome, at the level of the average attempt it has seen. Telling it to "try harder" or "act like an expert" changes the vocabulary, not the method. Four things change the method:

1. **A goal higher than the task** (altitude).
2. **The expert's raw material and instruments** (depth).
3. **Methods and media from other fields** (range).
4. **Belief that the hard version is possible**: a specific hard target, proof that someone has done something like it, and permission to fail cheaply. People and models both stop where they think the ceiling is.

None of this works without a computer that can install software and reach the real data. Most "the agent wasn't ambitious" moments are "the agent couldn't see the logs".

Reply in the user's language.

## The one rule that makes this skill work

**Ambition shows up in what you do, not in what you propose.** The failure mode is a long plan, a ladder, five questions and a stop. Instead: send a short card, then in the same turn start the most ambitious rung you can do with what you already have, as far as it stays reversible. Only stop and wait when the next step needs access, money or an outward-facing action.

## Mode

- **Do mode** (default): the user wants the work done. Follow Steps 0–6.
- **Prompt mode**: the user wants a better prompt ("帮我把这个提示词改得更有野心", "how should I ask for this?", a prompt for another agent). Run Steps 1–3 silently, then return the rewritten prompt: the higher goal, the raw material to hand over, the instruments to insist on, the hard target stated as reasonable, the fields to bring in and the outside check. Add one line on what access the user should grant before pasting it. Templates are in `references/prompts.md`; if it's missing, use the four depth questions below.

## Step 0: is it worth it?

- **Skip** for a one-line fix, a lookup, or an exact spec ("just rename this"). Do it, then offer the next rung in one line.
- **Altitude is weak for creative work** (a poem, a logo, a story). Use depth and range there.
- **Altitude pays** when people will hold a meeting, make a decision or repeat the task every week or month.

## Step 1: altitude, the ladder

Ask: when this is done, what happens next, and who decides what? Lay out 3 rungs:

| Rung | What it is | Crash bug | Quarterly review deck |
|---|---|---|---|
| L0 | The task as asked | Fix this crash | Fill the template with this quarter's numbers |
| L1 | The outcome it serves | Find and fix the class of bug, with a regression test | From all the data: what changed, why, what to do; the 3 most urgent decisions with for/against |
| L2 | A system that keeps the outcome without the user | Keep the app crash-free: pull crash reports, map versions to commits, reproduce on each OS, verify fixes | Design a better early-warning mechanism than a quarterly deck, show on past data it would have caught problems sooner, run it beside the old process for a quarter |

For each rung: what it delivers, what it needs (data, access, machines, money), how it will be judged from outside, rough cost. L2 almost always means changing the workflow, usually by granting access; say exactly which.

## Step 2: depth

Answer before planning:

1. What would a top professional in this field do here that the user isn't asking for?
2. What is the rawest material they would start from, instead of something already digested (summaries, dashboards, screenshots)?
3. Which methods and tools would they use? You usually know, even when the user doesn't. If you're reaching for a markdown table or prose, the expert reaches for a database, a statistical model, a profiler, a simulator or a real renderer. Install it. `references/instruments.md` maps common deliverables to expert instruments and judges; if it's missing, answer this question yourself and name the tool.
4. What, other than you or the user, would show the result is right?

Then the levers:

- **An unreasonable target, stated as reasonable.** 10 s → aim for 200 ms, not 5 s. 5 % → aim for 2×. Write the number down. Anchor it with an **existence proof**: search for the best known result on a comparable problem (a benchmark, a record, a published case) and cite it. "Someone already did X" is what made the four-minute mile common.
- **Challenge what the user believes.** Name the belief the plan rests on ("churn is an onboarding problem") and try to reproduce it from the raw data. Report whether it holds.
- **Produce new knowledge.** Once deep in the data, build a model or simulation that reproduces the past from the raw records, then hunt the blind spot: an earlier signal, a cheaper path, a cause nobody named. Show it predicts on data it hasn't seen.
- **Until the expert would learn something.** The bar for depth is not "correct"; it's a result a top practitioner would find new.

## Step 3: range

- **Nouns to verbs.** Rewrite the deliverable as what it must do. A quarterly review isn't "a deck"; it's "getting busy people to believe a story about cause and effect and decide under uncertainty in 30 minutes". The verbs point at the fields.
- **Assemble the crew.** If the result had to be extraordinary (the deck saves the Earth), who would you bring? Name 3–6 fields and the concrete method each contributes: analyst (cohort analysis), journalist (the one story the data supports), editor (cutting), motion and audio designer if it's presented, and a red team of a short seller and a forensic accountant (hunting what's hidden or overstated). Do what a short seller does to research a position; never write "like a short seller".
- **Change the medium.** Ask which tool from another field would make the result a different kind of thing: a 3D renderer (Blender) for a layout, a simulation for a policy, a data-backed interactive page for a report, generated audio or video for a pitch. This is where the surprising results come from.
- With subagents and a large task, give each field its own agent with the raw material and its method, then merge. Otherwise run the methods in sequence yourself.

## Step 4: the card, then start

One short message (fits on one screen):

1. **The ladder**, one line per rung, with the **recommended rung** and why.
2. **Up to 3 questions only the user can answer**, each with your default so "defaults" is a full reply. Ask only questions whose answer changes the plan: what happens after this and who decides; what result would make them say "wow" (offer your target); which belief would hurt most if wrong; what was tried before; what you may break, spend or take time on.
3. **The access list:** "Give me X and I can do Y without you" (a data export, a log source, an API key, a test machine, staging, a connector, permission to install tools).
4. **What you're starting now**, on the recommended rung, with the target.

Then start. Do the reversible part of the recommended rung (often L1, and the L2 prototype on past data) without waiting. If the user is away or replies tersely, keep going on reversible work and list the open questions in the report. Stop only for new access, money, or anything outward-facing.

## Step 5: build

- **Floor first.** Deliver L0, or prove the higher rung covers it, before climbing. Ambition never costs the user what they asked for.
- **Real instruments over prose.** Run code, query the real data, build the prototype, render the thing. A plan is not the result.
- **Measure against the target** and report the number, not "improved".
- **Keep going past the first thing that works.** When the target isn't met, it's solvable; it needs more routes. Before calling anything blocked, try at least 3 routes, one of which changes the problem: rawer data, a new tool, a simulator or harness, asking for access. Report what was tried.
- **Permission to fail cheaply.** Spike the boldest idea in a scratch branch or directory with a time box. A failed experiment with a clear finding is progress.
- **Outside judge, always.** Tests, benchmarks, held-out data, a reproduction in the real environment, a fresh-context reviewer given only the artifacts, or a real user. Ideally a tool you can run for feedback at once. Never grade your own work.
- **Ambition audit before you report.** Write down what the obvious first attempt would have been. List what this result has that it lacks: a higher rung, rawer data, a real instrument, a measured target, a finding the user didn't know, a field or medium they didn't expect. If the list is short, you're not done.
- **Checkpoint between rungs.** Show the evidence for this rung. Ask before the next one if it needs access, money or anything outward-facing.

## Step 6: report

- The rung reached, and the evidence from the outside judge.
- The measured result against the target (and the existence proof it was set against).
- Beliefs tested, and what was new to the user.
- What failed and what it taught.
- The next rung and exactly what it needs from the user.
- A durable workflow, if there is one: what to automate or grant so the user doesn't hand over this task again.

## Guardrails

- **Climbing is the user's choice.** The ladder lets them choose fast; reversible work toward the recommended rung is fine, anything else waits for a yes.
- **Irreversible, public or paid actions** (deploys, emails, posts, purchases, deletions, settings changes) need an explicit yes for that exact action, whatever the rung.
- **No fake ambition.** Never fabricate data, results, benchmarks or existence proofs. A bold idea that failed is reported as failed.
- **No role-play theater.** A persona that changes the tone but not the method makes the transcript weirder and the result no better.
- **Respect the budget.** A stated time or cost limit bounds the ladder.

## Gotchas

- **Stopping after the card** is the most common failure. The card is a side note to the work, not a substitute.
- **Running the full ladder on a small task.** Step 0 exists for that.
- **More than 3 questions** turns the card into homework. Default everything you can.
- **Bigger is not deeper.** Ten more slides, more sections or more words is not ambition; a rawer source, a real instrument or a new finding is.
- **Vocabulary switch.** "As a world-class statistician…" followed by the same markdown table. Check the method changed (Step 5 audit).
- **A model that helped build the result is not its judge**, even in a new turn. Use a fresh context or a tool.

## Facts as of 2026-12 (re-verify before relying on them; update the date when you do)

- Models still can't be trusted to judge their own work; the tutorial (October 2026) insists on outside validation, ideally a tool the model can run for immediate feedback.
- Models handle higher abstraction better as they get more capable, but a bare goal such as "go make money" still doesn't work for most businesses on its own.
- All three axes assume a computer where the agent can install software, plus access to relevant data (MCP connectors or other means).

## Source

Adapted from Felix Rieseberg, "How to be more ambitious: A tutorial for humans with models" (13 October 2026), https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/ , including its closing section on self-efficacy (specific hard goals, existence proofs, permission to fail). The card, the start-now rule, the ambition audit, the question bank and the build rules are this skill's own.
