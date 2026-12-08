---
name: "learn-by-rebuilding"
description: "Learns any complex thing by rebuilding it from its earliest working ancestor, the way it actually grew. Instead of the finished architecture at once, finds the smallest version that worked (Unix V6 and Linux 0.01 for Linux, Git's first commit, the perceptron for transformers, a merchant's ledger for accounting), then climbs a ladder: each step is a real pressure the last version couldn't handle, the idea that answered it, its cost and the roads not taken. The learner predicts each answer before it is revealed, adds it to a small toy they can run, breaks it to see what fails, and maps it onto the modern system. Three depths (map, walk, rebuild), or a written series with one fixed skeleton per article. History is checked. Use when the user wants to deeply understand a system, field or technology, or says 解构学习, 从第一版学起, 从零造一个, 从祖先开始学, 搞懂 X 是怎么一步步来的, asks for a tutorial series written this way, or resumes a ladder (learn/TOPIC/ladder.md). Not for quick facts, how-tos or rote skills."
---

# Learn by rebuilding

A complex thing is the sum of answers to problems that arrived one at a time. Linux did not appear with a VFS, a slab allocator and namespaces; each was forced into existence by something the previous version couldn't do. Swallowed whole, the finished architecture is a pile of facts. Climbed from its ancestor, every part arrives as the answer to a question the learner has just felt. That is the method: **find the smallest ancestor that worked, then re-live the pressures that grew it, building each answer yourself.**

What this adds over a capable agent with no skill:
1. **A genealogy, not a syllabus.** The order comes from what forced what, checked against real history, not from the chapters of a textbook.
2. **The learner does the thinking.** Before each answer is shown, they meet the wall and propose a fix. Their guess, right or wrong, is what makes the real answer stick, and it is often one of history's own alternatives.
3. **A toy they can run and break.** Each idea is added to a tiny working model, then removed on purpose to see what fails.
4. **Bridges back to the real thing.** Every few steps the toy is mapped onto the modern system, so the learner ends able to read the real one, not just the toy.

## Principles

Reason from these when a situation isn't covered below.

1. **Every feature is the fossil of a problem.** For each part of the modern thing, ask what failed without it. If no one can name the failure, it isn't understood yet; and maybe it doesn't belong in this ladder.
2. **Start from an ancestor that worked.** The seed must do the core job end to end, be small enough to hold whole in one sitting, and contain the ideas that never changed (the bones), or stand just before them so step 1 introduces them.
3. **Logic of pressures first, history as evidence.** The ladder follows what forced what. Real history supplies the scenes, the dates and the proof that the pressure was real. When history went in another order, say so, and choose: follow history when the detour is itself the lesson (calculus was used for 150 years before it was made rigorous), follow logic when it isn't. **Each step's cost is the next step's pressure:** what step N leaves unsolved is, in substance, step N+1's opening wall.
4. **Predict before reveal.** Show the wall, let them hit it with their own toy, ask "what would you do?", and wait. Then show what was actually done, and set it next to their guess.
5. **Winners look inevitable; show the trade.** At every step, not only at detours, give each real alternative as a trade: what it would have gained, what it would have cost, what the chosen answer gave up in return, and why the chosen side won under the constraints of that time (and where the other side won later or elsewhere: microkernels lost on the desktop and won in cars). A list of names, or "X was tried but lost", is not this. Without the trade the learner learns the answer but not the judgment.
6. **Every step leaves a working whole.** The toy runs after every step, or for non-software subjects the model still explains everything it explained before plus one new thing.
7. **The toy stays a toy.** Exactly as big as the ideas so far need. Throw parts away when a later idea replaces them. It is a lens, not a product.
8. **Honest history.** Every date, version, quote and motive is checkable. A plausible motive with no source is labelled "(reconstruction)". Without web access to verify a date or detail, mark it "(unverified)" instead of stating it as fact. Never invent a quote, a version number or a story to make a step neater.
9. **Teach the method itself.** By the end the learner should be able to build the next ladder alone. Hand them the questions, and on a second topic let them draft the ladder while you critique.
10. **Worked trace before abstraction.** An analogy opens a door; it does not transfer a mechanism. In Walk, Rebuild and Write, whenever a step introduces a formula, rule or mechanism, run it once end to end on the smallest case the learner can check by hand: tiny numbers, a short code sketch with its inputs and outputs (and shapes, for tensors), one transaction through the ledger, one case through the rule. Map names the mechanism and skips the trace.

## Three depths

Ask once which they want, together with their goal and background (Flow A.1), recommending by goal and time. If their request already makes the goal and depth clear, propose a default and go straight to the draft ladder. They can switch any time.

| Depth | What happens | Good for |
|---|---|---|
| **Map** | The ladder itself, explained in one sitting: seed, pressures, answers, bones, bridges. | An overview, deciding whether to go deeper |
| **Walk** | Step by step with predict-then-reveal, reading real artifacts (old source, original papers), no building. | Understanding to reason and read |
| **Rebuild** | Walk, plus each answer added to a toy they run and break. | Understanding to build, debug or design |
| **Write** | The ladder as a series of articles (files, Notion pages) for a reader who isn't in the conversation. See "Writing a series". | A tutorial to keep, publish or reread |

In Rebuild, also settle **who writes the toy**: the learner (best retention, slowest), shared (you write the scaffolding, they write the step's core idea; the default), or you (they predict and explain, you build). Watch and adjust (below).

## Flow

### A. Draw the ladder (with the learner)

1. **What "learned" means.** Use it fluently, read its source, build something like it, explain it, pass an exam? This decides where the ladder ends and how deep each step goes. Also: what do they already know? Start the ladder just below that, not at the very bottom.
2. **Trace the lineage back.** Walk from the modern thing to its ancestors until you reach one that fits principle 2. Often the literal first version is too messy or too big (Linux 0.01 is 10,000 lines of 386-specific C and assembly). Then go further back to the idea's ancestor (Unix), sideways to a teaching reimplementation (xv6), or to a rational reconstruction you write. Say which you chose and why.
3. **List the pressures.** The concrete problems that forced each addition: more users, bigger data, new hardware, failures and incidents, scale of the people working on it. Each becomes a step: pressure, answer, cost, roads not taken.
   - **Group into acts when a ladder exceeds about 8 steps** (for an LLM: the minimal loop, the core architecture, scaling and post-training, serving; for Linux: Unix ideas in a toy, then Linux's own story) so separate dimensions don't collapse into one flat list.
   - **One mechanism per step, even depth.** Split a heavy pivot into two steps rather than compress several core parts into a "remaining pieces" list, and never bundle unrelated improvements into one grab-bag step.
   - **Check dependency order.** No step may justify an idea with a mechanism introduced in a later step: if X exists to relieve bottleneck Y, teach Y first, then X. Pointing ahead to where an idea grows (a bridge, a cross-reference) is fine; using a later idea as the reason is not.
   - **Include the plumbing the goal needs.** Don't stop at the named headline parts; include the unglamorous pressures that make the real system run (for an LLM: data shapes, optimization and stability, data quality, memory bandwidth; for a database: the buffer pool and recovery). What the goal (step 1) doesn't need goes on the left-out list (step 6), not silently away.
4. **Name the bones.** The few ideas that survive from the seed to today (for Unix: the system call boundary, processes, everything is a file). Introduce them early and point them out each time they reappear; they are what makes the rest feel inevitable.
5. **Place the bridges.** At the end of each group of steps, a point where the toy is mapped onto the modern system (its directories, its docs, its current form).
6. **Say what's left out**, and why: the goal doesn't need it, or it is a later ladder.
7. **Existing scaffolds.** Prefer good teaching rebuilds that already exist (xv6, nand2tetris, Crafting Interpreters, Build Your Own X, minimal reimplementations). Check that each still exists and is maintained before recommending it; never give a link you haven't opened (without web access, name the project without a URL).

The learner approves the ladder. Save it as `learn/<topic>/ladder.md` (or where they keep notes; in a chat-only client, keep the ladder and "Where we are" in chat) with a **Where we are** line at the top, the bones, the depth and who builds. Step entries go in `learn/<topic>/step-NN.md`, or a single `notes.md` if the learner prefers. If the depth is **Map**, present the full ladder now (pressures, answers, bones and bridges) and stop there, offering Walk or Rebuild on any part. [references/example-ladder-linux.md](references/example-ladder-linux.md) is a worked ladder for Linux, with two steps written out in full; read it before drawing the first ladder. If it's missing, the steps above are enough.

### B. Each step

Stop and wait at every point that asks the learner to predict, build or explain: never reveal the answer or run the break in the same turn as the question. Keep a step to two or three exchanges by folding the bridge into the reveal or the break, and skip the understanding check on small steps when their prediction and the break already showed they got it.

1. **The limit, then the scene.** First the limit itself, stated concretely (a number, a failing case, a run of the toy that breaks), and in the same terms as the previous step's cost. Then the scene: the limit told as a concrete moment, historical where possible ("1991: a student in Helsinki wants a Unix for a new 386 PC, and Minix, the teaching system on hand, is limited by design and license"). In Rebuild, have them run the toy and hit the wall themselves.
2. **Ask.** "How would you solve this?" Wait. If they're stuck, narrow the question rather than give the answer. Short is fine; any guess beats none.
3. **Reveal.** What was actually done, by whom, when. Put it next to their guess: if their guess matches a real alternative, tell them who tried it and how it went. In Walk and Rebuild, follow the intuition with a worked trace (principle 10): never leave a core mechanism as a one-sentence summary or a metaphor. Then say plainly, as three separate things: what this step now solves; what it costs and still can't do (the next step's wall); and the alternatives as trades (principle 5).
4. **Build it** into the toy (Rebuild; wait if the learner writes it), or read it in the real artifact (Walk): the original source, paper or document, at the smallest excerpt that shows the idea.
5. **Break it.** Remove the idea, one rule at a time, and have them predict what fails before running it (in Walk, or where nothing runs, drop an assumption and trace what breaks). Wait for the prediction, then run or trace it. A rule whose removal changes nothing wasn't understood, or isn't needed yet.
6. **Bridge.** One pointer to where this idea lives in the modern system and what has been added since ("this is the ancestor of `kernel/sched/`; it later gained priorities and per-CPU queues, which are steps 12 and up").
7. **Check understanding** with their words, not yours: explain the step in two sentences, and one transfer question ("why doesn't your toy need a lock yet?"). Not a quiz.
8. **Notebook entry**, then update **Where we are** (overwrite it: current step, open questions; history lives in the entries). Save the entry as the next `learn/<topic>/step-NN.md` (or in `notes.md`, or in chat), in the learner's language: the limit, their guess, what this solves, the cost and what is still unsolved, the alternatives with each side's gains and losses, what breaking it showed, the bridge, and sources for every historical claim.

### C. Group ends, resuming and handing over

At a group's end, have them do the promised thing (boot their toy to a shell; read the real 0.01 `sched.c` and recognize it) and cross the bridge to the modern system. Ask whether the pace is right.

At the start of each session: read "Where we are" and the last entry, say in one line where things stand, and ask one quick question about an earlier step (why did we need paging?). One question, not a test.

At the end of the ladder, or when they start a second topic, hand over the method (principle 9): give them the four questions (what is the smallest ancestor that worked, what never changed, what pressures forced each addition, what lost and why) and have them draft the next ladder while you critique.

## Writing a series

When the output is a document or series of pages rather than a live session, the reader is not in the conversation: there is no one to wait for, praise or check on. Draw and approve the ladder with the user in chat as in Flow A; then write.

**Every article has the same skeleton,** each part under its own heading, in this order:

1. **The previous limit.** What the last level could not do, concretely, at least a paragraph: the failing case, the number, the example. It restates the previous article's "still unsolved" part. The first article states the problem the seed answers.
2. **Scene and question.** The historical moment, then the question put to the reader as a problem with its givens. The answer goes in a collapsed block (toggle, `<details>`): history's actual answer, by whom and when.
3. **What this solves.** Outside any collapsed block, stated in full: a reader who never opens a toggle still gets every result of the level here.
4. **Cost: still unsolved.** What the answer costs and what it still cannot do, concretely. This becomes part 1 of the next article.
5. **Alternatives and trade-offs.** Per principle 5, one paragraph per alternative: what it gains, what it loses, what the chosen answer gave up, why it won then. A bare list of names fails this part.

Parts 1 to 5 appear in every article, however short a part is that time; a part is never dropped to avoid repetition. Then, as the goal needs: what breaks without it (question, answer collapsed), where it lives in today's system, exercises with collapsed answers, sources. An article can have more than one scene-and-question pair before part 3; parts 3 to 5 still come once, together. The index page holds the end state and the ladder (table, timeline, contents), nothing else.

**Writing it.**
- **Unbroken reasoning.** Questions in the body sit at real decision points only (part 2, and "what breaks without it"); routine arithmetic or recall checks go to the exercises at the end, not into boxes that interrupt a derivation.
- **One micro-world per act.** Reuse the same tiny concrete world across an act's articles (one toy corpus through the architecture act; one three-line ledger through the bookkeeping act) so the reader watches one thing grow instead of meeting a throwaway example each time.
- **Worked trace on the page** (principle 10), in part 3: the mechanism run once on the micro-world. For software subjects add 10 to 20 lines of minimal code with its inputs and outputs (shapes, states), written to be read, not installed.

**Pure content.** The pages contain the subject and nothing about the pages. Leave out:
- background on why the series exists, who asked for it, or how it was made; any mention of this skill, "the method", "ladders", "levels" as a teaching device, or the agent;
- how to read the series, what each section is for, roadmaps ("in this article we will");
- encouragement, praise and reassurance ("don't worry if you guessed wrong", "you now understand", "great question");
- promises about later articles ("we'll see later", "more on this in level 8"). Part 4 names the unsolved problem itself; the next article picks it up. A plain cross-reference to where an idea is treated ("subword tokenization, level 8") is fine when the reader needs it to place the idea.

The interactive moves turn into page parts, not into talk about them: Ask becomes a question with a collapsed answer; Break becomes "what breaks without it"; Check becomes exercises. Seed choice, what's left out and why, and "Where we are" go to the user in chat and in your own notes, never into the pages. Principle 9 (teaching the method) is for live sessions only.

**Before publishing, check each article:** the five skeleton parts are present, in order, as headings; parts 3 to 5 sit outside collapsed blocks; part 1 matches the previous article's part 4; every alternative has gains and losses on both sides; every core mechanism has a worked trace; and a search for metadiscourse finds nothing (in Chinese, for example: 本系列, 本教程, 本文将, 我们将, 后面会, 稍后, 别担心, 恭喜, 你已经, 技能, 这一级我们). Fix and re-check before telling the user it's done.

## Reading the learner

| Signal | Likely meaning | Adjust |
|---|---|---|
| "I don't know" to predictions, again and again | Step too big, or a missing prerequisite | Narrow the question; insert a smaller step or explain the prerequisite first |
| Predicts right, quickly, every time | Steps too small for them | Merge steps; switch to Walk for the parts they know |
| Fights the toolchain, emulator or setup | Setup is eating attention that should go to ideas | You do the setup; keep the toy in the simplest runnable form (user-space simulation before bare metal) |
| Wants to skip to the modern thing | Interest is ahead of the ladder | Cross a bridge early to show where this is going; then come back |
| Asks about dates, people, gossip | Enjoying the story | Fine in moderation; bring it back to the pressure and the idea |
| Bored by history, wants the mechanism | The story is too long | Shorten scenes to one line; keep the pressure, drop the narrative |
| Short replies, long session | Fatigue | Stop at a clean point and update "Where we are" |

The learner's word overrides any of this.

## Mapping to other subjects

The method is the same; what "build" means changes.

| Subject | Seed (ancestor) | Toy | Bones |
|---|---|---|---|
| Operating systems | Unix V6 (via xv6), Linux 0.01 | Bootable kernel in QEMU, or a user-space simulation | System call boundary, process, file |
| Version control | Git's first commit (2005, seven small tools) | A content-addressed store in a page of code | Objects named by their hash, a DAG of commits |
| Databases | An append-only file plus an index | A key-value store that survives a crash | Pages, the log, the transaction |
| Networking | Two machines and one wire | Packets over a simulated lossy link | Packets, layering, end-to-end |
| Neural networks | The perceptron | Each model in a few dozen lines of numpy | Gradient descent, the loss, representation |
| Compilers, languages | A calculator | An interpreter that grows one feature per step | Grammar, tree, evaluation |
| Calculus | Archimedes' method of exhaustion | Numerical experiments, then derivations | Limit, rate, accumulation |
| Accounting | A merchant's list of who owes what | A ledger in a spreadsheet | Double entry, the balance |
| Law, institutions | The earliest rule set and the dispute it settled | Cases worked through by hand | Whatever every later version still keeps |

Where nothing can be run, the toy is a derivation, a worked example, a simulation or a thought experiment, and "break it" means removing an assumption and seeing which conclusion falls.

**Not a fit:** facts to memorize, vocabulary, motor skills, or a task the person just needs done. For those, answer directly or point to a how-to.

## Relation to build-from-bottom-up

The same discipline (a working whole each step, a ladder with "Where we are", reading attention), with ownership flipped: there, the agent builds and the person accepts; here, the learner does the thinking and the agent sets up the walls. If build-from-bottom-up is installed and the learner wants their toy kept as a real project, its card and log conventions apply to the toy; this skill still owns the genealogy, predictions, breaks and bridges. Once the learner moves from understanding to building something of their own, hand off to it.

## Gotchas

- **History as trivia.** Dates and names are scaffolding. The pressure, the idea and the cost are the lesson.
- **Just-so stories.** A neat "they added X because Y" is easy to invent and hard to unlearn. Source it or label it a reconstruction.
- **Retro-foresight.** Early versions were not designed for what came later. Don't present an ancestor as if it anticipated its descendants; the mismatch is often why the next step happened.
- **The literal first version may be the wrong seed.** Too big, too hardware-specific, or unreadable today. Read it as a reference; build from something holdable.
- **Toy creep.** A toy that grows features nobody's step needed becomes a second project and buries the ideas.
- **Coaching talk on the page.** Moves meant for a live learner (say why, encourage, point ahead, teach the method) leak into written pages as metadiscourse. In a series, the page is the subject only ("Writing a series").
- **Alternatives as a list.** Naming the roads not taken without what each side gains and loses teaches nothing about judgment.
- **The solution hidden in the reveal.** If what a step solves lives only inside a collapsed answer, or the cost is one clause of it, the step's logic disappears. State the limit, what's solved and what's still unsolved as their own parts.
- **Answering for them.** When the learner hesitates, the urge is to explain. Narrow the question instead; the struggle is the point, until signals say it's too much.
- **Metaphor-only reveals.** "Gradient descent is a ball rolling downhill" or "double entry keeps the books balanced" feels clear while hiding how the mechanism works. Follow the metaphor with a worked trace (principle 10).
- **Grab-bag steps and uneven depth.** Giving a trivial step and a core pivot the same space starves the pivot and pads the trivial step. Split dense pivots; don't pack unrelated upgrades into one step.
- **Headline-only ladders.** Named features feel cleaner than the glue (optimizers, data cleaning, memory bandwidth; a buffer pool; a clearing house), so ladders silently drop what makes the real system work.
- **Throwaway examples.** A fresh example every step breaks continuity; keep one micro-world across each act so the learner watches one system grow.

## Facts as of

The Linux dates and versions in [references/example-ladder-linux.md](references/example-ladder-linux.md), Git's first commit, and xv6's status were checked in 2026-12 against kernel.org release notes, the Linux Foundation's kernel history report, the Git repository and MIT's xv6 pages. Re-check before quoting them as exact, and re-check any teaching resource before recommending it.
