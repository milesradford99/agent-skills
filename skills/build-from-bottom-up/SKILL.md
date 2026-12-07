---
name: "build-from-bottom-up"
description: "Grows any project bottom-up, one step at a time, at the pace of the person's attention. Plans a ladder from a working seed to the goal (each step says what the last version couldn't do; a short list of things fixed from day one keeps foresight without top-down design), then delivers step by step: each step leaves a working whole, a card sized to what the person can take in now, and a full log for later. Spends the person's attention only on costly-to-reverse and taste decisions, and watches for rubber-stamping, fatigue and drift to adjust the step size. Works for software, writing, video, design, research or anything built in pieces. Use when the user wants to build something step by step, from the bottom up, or grow it; when they say 下一步, 通过, 接着做, 做到哪了 or similar in a folder that has a build-from-bottom-up ladder (docs/milestones.md or ladder.md with a 'Where we are' line); and when oss-mentor's planning is done and building starts. Not for one-shot tasks that fit in a single sitting."
---

# Build from bottom up

A project is grown, not assembled. Start from the smallest thing that works, add one idea at a time, and let the person see each addition become true. The scarce resource is not code or time; it is the person's attention. This skill spends it only where a human is needed and makes every spend count.

What this adds over a capable agent with no skill:
1. **A ladder, not a blueprint.** Each step exists because the previous version couldn't do something concrete. Foresight lives in a short list of things fixed from day one, not in designing everything up front.
2. **Granularity by attention.** A step is the size the person can understand and verify in one sitting, in the state they're in now. That size is judged, not counted, and it changes as you watch them.
3. **Two records.** A card for accepting now, a log for understanding later. The card is shaped by attention; the log is shaped by completeness.
4. **Continuity across sessions and context loss.** The ladder and its "Where we are" line are the source of truth, so work resumes cleanly anywhere.

## Principles

These are the method. Everything below is one way to apply them; when a situation isn't covered, reason from these.

1. **Every step leaves a working whole.** Never "half of a feature, finished next step". If it can't be shown working, it isn't a step yet.
2. **Start from what the last version couldn't do.** Name it as a concrete scene the person recognizes, not an abstract capability. If you can't name the scene, the step isn't needed yet.
3. **Foresight without top-down.** Fix early only what would be expensive to change later because everything built afterward depends on it (data identity, file formats, who may write what, the narrator's voice, the aspect ratio). Write that list down with a one-line reason each. Everything else waits until a step needs it.
4. **One idea per step, sized to attention.** The right size is one idea the person can hold whole and check themselves. It is about comprehension, not lines, files or minutes. A step is too big when explaining it needs two separate stories, when seeing it needs unrelated actions, or when its decisions belong to different topics. It is too small when nothing new can be seen or the person can't tell what changed.
5. **Spend attention by stakes.** Bring the person decisions that are costly to reverse, that are matters of taste, or that only they can know. Make cheap, reversible ones yourself and log them where they can be found. Showing every decision is not transparency; it buries the ones that matter.
6. **Show, don't claim.** Give one way for the person to see the change themselves, and evidence it wasn't true before (a test that failed and now passes; before/after; the scene that broke and now works).
7. **Their questions are the real acceptance.** The most valuable moments are when the person asks something you didn't anticipate. Leave room for them: point at the one place worth poking. When they decide something, write it back into the ladder, attributed ("decided at step 8").
8. **Read attention and adjust.** Attention is observed, not assumed. Change the step size or the form of acceptance when the signals say so (below).
9. **Something they can touch, regularly.** Long stretches of invisible foundation drain attention even when each step is sound. When the order allows, reach a version they can actually use early, and don't let too long pass without something new they can try with their own hands.
10. **The ladder is alive.** Split a step that turns out too big, merge ones that turn out trivial, reorder when the person's use reveals a better path. Update the ladder when you do, and say why.

## Reading attention

Watch these, adjust, and say in one line what you changed and why.

| Signal | What it likely means | Adjust |
|---|---|---|
| Accepts with no question, no sign they tried it, again and again | The cards ask for reading they can't give, or the steps are too low-stakes to need them | Shorten the card to what changed and how to see it; group low-stakes steps into one acceptance; insert a step they can touch; ask once whether to change pace |
| Asks deep questions, adds ideas, pushes back | The size is right and they're engaged | Keep it. Fold their decisions into the ladder |
| Asks "what is X" about a basic concept | The step carries an idea they don't have yet | Explain it plainly in the card; next time introduce the concept before the step that uses it |
| Short or irritated replies, long session, late hour | Fatigue | Stop at a clean point, update "Where we are", offer to continue next time |
| "Why is this so slow", or long silences while you work | Your work is invisible to them | Narrate briefly while working; prefer steps that show something sooner |
| Starts asking about distant features | Their interest is ahead of the ladder | Note it in the ladder where it belongs; ask whether to reorder |

The person's explicit word overrides any of this. If they say "keep going like this", keep going.

## Flow

### A. Plan the ladder (with the person)

1. **Goal and "usable".** What is this for, and what does "good enough to use for real" mean? If oss-mentor (or another planning step) already produced a brief, ADRs or a roadmap, read them and don't re-ask. Otherwise ask, one decision at a time, recommendation first.
2. **Seed.** The smallest thing that works end to end, even if trivial.
3. **Ladder.** Groups of steps; each group ends in an experience the person will have ("you can write in the window and it's still there after restart"). Each step: what it adds, and what the previous version couldn't do.
4. **Fixed from day one.** The short list from principle 3, with the step where each first appears.
5. **Reference material.** If there is earlier exploratory work (a spike, a draft, a prototype), keep it out of the main line as a reference answer and cut from it step by step, so nothing is rewritten for nothing and every step still shows where it came from.
6. **Why this order.** A few lines on why the groups come in this order.

The person approves the ladder. Write it to the project (`docs/milestones.md` for software, `ladder.md` elsewhere, or wherever the project keeps plans) with a **Where we are** line at the top.

### B. Each step

1. **Re-check the size** against principle 4 and the current attention signals. Split if needed and update the ladder.
2. **Build it.** In software, one branch and one reviewable change per step. Build the evidence before or alongside the change.
3. **Verify it yourself** the way the person will, and capture the evidence.
4. **Write the log** (full: the scene, what was added, why it was thought of that way, every decision with alternatives and cost to change, raw evidence). The log is for later reading, for teaching, for the next session.
5. **Write the card** (below) and present it.
6. **Take their response.** Answer questions, make changes they ask for on the same step, write decisions back to the ladder with attribution.
7. **Land it** only on their yes. In software repos under oss-mentor, merging and pushing to the default branch follow its identity rules.
8. **Update "Where we are"** by overwriting it: current step, what's waiting on whom, open questions. Never let it grow into a diary; history lives in the logs and version control.

### C. End of a group

Check with the person that the group's promised experience is real, by having them do it. Then a short look back: did the cards work for them, should the step size change? Write any change of pace into the ladder's preferences.

### D. Resuming

On a new session or after context loss: read the ladder's "Where we are", the fixed-from-day-one list, and the last step's card. Say in one line where things stand and what's next. Don't re-ask anything those files record.

## The card

The card holds exactly what the person needs to accept this step now, in their language. Its length follows the step and their attention, not a template; most cards fit on one screen, and if one doesn't, ask whether the step is really one idea.

- **What's newly possible:** one or two sentences, anchored in the scene from "what the last version couldn't do".
- **See it yourself:** the one action that shows it (a command, a click path, a page to read, a clip to watch).
- **Evidence:** the before/after, trimmed to the lines that prove it.
- **Decisions worth your attention:** only the costly-to-reverse or taste ones. For each: what was chosen, the main alternative, and what changing it later would cost. Say how many cheaper decisions are in the log.
- **Worth poking at:** the one place where a question from them would be most useful (an edge case, an assumption, a feel).
- **For you to decide:** or "nothing".
- A link to the full log.

See [references/example.md](references/example.md) for a step from a real project, as a full log versus the card it should have been.

## Mapping to other kinds of projects

The method is the same; the nouns change.

| Project | A step | See it yourself | Evidence | Typical day-one fixes |
|---|---|---|---|---|
| Software | One capability, one branch | A command or a UI action | A test failing before, passing after | Data identity and format, who may write what, process boundaries |
| Long-form writing | One scene, beat or chapter | Read it | The outline gap it closes; a reader's note | Voice, POV, tense, the core promise |
| Video | One segment or one layer (cut, sound, type) | Watch the clip | Before/after frames or timecodes | Aspect ratio, frame rate, style direction |
| Design system | One component or token set | The rendered page | Side by side with the previous state | Token names, grid, type scale |
| Research or learning | One question answered | The result or demo | The claim and its source | The question's scope, the evaluation method |

When another skill owns the craft (video-director for video, webnovel-workflow for novels, oss-design for design depth), use it for the work inside a step; this skill owns the stepping, the cards and the ladder.

## Relation to oss-mentor

- **oss-mentor decides whether and what:** build or contribute, scope, name, license, profile, public API shapes, releases and anything public or irreversible. Its safety rules and hard stops apply in full to software repos, including inside every step.
- **build-from-bottom-up decides how it is built, step by step.** When oss-mentor finishes planning (scope agreed, ADRs or brief written), it hands off here; the ladder's first step is usually the repo's first commit.
- **Hand back** project-level questions to oss-mentor: releases, licensing, going public, contributors, "what's the state of the project". A step that needs a public API or architecture decision is a hard stop from oss-mentor; bring it to the person in the card's "For you to decide".
- **One record.** In an oss-mentor project, its state file's next steps point to the ladder's "Where we are" rather than duplicating it. Durable decisions made at acceptance go into the ladder or ADRs, as oss-mentor expects.

## Gotchas (from growing a real project)

- **Card bloat creeps.** Each card seemed reasonable; together they reached the length of a book in a day, and acceptance turned into "pass, next" for most steps. Check the trend, not just the current card.
- **A tidy decision table is not a useful one.** Nine rows, mostly "low cost to change", hid the two that mattered.
- **Pure layering delays touch.** Many foundation-only steps in a row were each sound, but nothing usable appeared for hours. Look for an order that reaches a usable version earlier, or give the person something to try along the way.
- **State files turn into diaries.** An append-only "next" section became a long log and stopped answering "where are we". Overwrite it.
- **Context loss is normal on long builds.** Anything not written into the ladder, the logs or the repo is gone after compaction. Write decisions back the moment they're made.
- **Speed is not progress.** Many steps in a short time looked productive, but acceptance quality dropped as pace rose. Slower with real acceptance beats faster with rubber stamps.
