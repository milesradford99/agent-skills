# agent-skills

Skills for building open-source software, making videos, writing Douyin finance scripts, reading China's A-share rescue cycle, pushing an agent past its average first attempt, and checking whether a piece of writing reasons soundly, with an AI coding agent. They stay useful as models get stronger because they encode judgment, safety lines and proportion, not tips the model already knows.

| Skill | What it does | Use it when |
|---|---|---|
| [`oss-mentor`](skills/oss-mentor/SKILL.md) | Audits your repo, does routine setup as reviewable PRs with test evidence, and brings you at most 3 decisions at a time with a recommended default. Name, license, scope, public API, taste and releases stay yours. | Starting or open-sourcing a project, asking "what's next?", getting ready for contributors, preparing a release, or contributing to someone else's project |
| [`oss-design`](skills/oss-design/SKILL.md) | Product, tech and UI/UX design that is conventional where users expect it and distinctive where it counts. Picks a depth tier, lets you steer by reacting to options, and tests with a fresh agent and a blind critic. | Designing a feature, a public API or architecture, a CLI's ergonomics, a UI flow, or launch visuals |
| [`build-from-bottom-up`](skills/build-from-bottom-up/SKILL.md) | Grows any project from the bottom up: software, writing, video, design or research. It plans a ladder from a working seed (each step says what the last version couldn't do, plus a short list of things fixed from day one so foresight doesn't need top-down design), then delivers one step at a time. Each step leaves a working whole and a log written like a tutorial chapter, with real evidence (including breaking each rule on purpose to see what catches it), behind a short card that holds only what needs you. Your attention goes only to decisions that are costly to reverse or matters of taste, and it watches for rubber-stamping and fatigue to change the step size. Principles, not quotas. `oss-mentor` hands building to it once planning is done. | Building something step by step and wanting to understand and accept every step, or saying 下一步, 通过 or 接着做 on a project that has a ladder |
| [`learn-by-rebuilding`](skills/learn-by-rebuilding/SKILL.md) | Learns any complex thing the way it grew, instead of swallowing the finished architecture. It finds the smallest ancestor that worked (Unix V6 and Linux 0.01 for Linux, Git's first commit, the perceptron for transformers), then climbs a ladder where each step is a real pressure the last version couldn't handle and the idea that answered it, with its cost and the roads not taken. You predict each answer before it's revealed, add it to a small toy you can run, break it on purpose to see what fails, and cross bridges back to the modern system. Three depths (map, walk, rebuild); history is sourced and reconstructions are labelled. Includes a worked ladder for Linux. | Wanting to really understand a system, field or technology, or saying 解构学习, 从第一版学起 or 从零造一个 |
| [`video-director`](skills/video-director/SKILL.md) | Turns loose inspiration into a finished video. It locks the format first, asks you at most 3 easy questions and shows five directions as keyframes to react to, with a story card to confirm what it says. It builds the video as code in whatever renderer the idea needs, continuous by default with words on screen instead of slides and a synthetic voice. Tuning notes become small data edits, and only changed segments re-render. A blind reviewer loop runs before delivery. | Making motion graphics, explainers, knowledge shorts, promos, animated shorts, lyric videos, trailers, visualizers or music edits from a song, a link or an idea |
| [`rescue-a-stock`](skills/rescue-a-stock/SKILL.md) | Reads where China's A-share market stands in the state rescue and clearing cycle. It pulls live index, leverage and ETF data, classifies each intervention by who pays, sets a stage per market segment with rule-based confidence, and explains it as a causal chain with a test for every link. Analysis only: it gives no trade advice. | Asking whether a policy or market bottom is in, whether the National Team is really buying, what a meeting means, or what would trigger the next rescue |
| [`narrative-dcf-valuation`](skills/narrative-dcf-valuation/SKILL.md) | Values any listed stock with the closed-form DCF from the book 穿透叙事 (Zou Peixuan, 2026). It reverses the price into the implied earnings ceiling, replays the book's case-study routine (implied-ceiling timeline, revision path, leading variable, margin and event checks), and ends with a fair value, a fair ceiling and the contradictions the market hasn't priced. Each run delivers a technical report that opens with a glossary and formula guide, and a plain-language version for readers new to the book. Its calculator reproduces the book's tables exactly. Analysis only: it gives no trade advice. | Asking what a stock's price implies, what a fair PE or value is, or anything about 业绩天花板, 隐含预期 or 叙事估值 |
| [`douyin-finance-koubo`](skills/douyin-finance-koubo/SKILL.md) | Writes Douyin (抖音) finance and business 口播 scripts in Mandarin. It checks what everyone already says on the topic, requires at least two pieces of material others lack, pushes the insight past the first layer and hands the viewer a reusable judgment tool. It designs retention as a chain of questions, drafts in spoken Chinese with the structural tells of generated text ruled out, and runs cold reads for drop-off, takeaway, follow and voice before delivery. It never invents people or experiences and gives no trade advice. | Writing, rewriting or auditing a finance, macro, policy or business-commentary script for Douyin |
| [`miao-yanliang-macro-lens`](skills/miao-yanliang-macro-lens/SKILL.md) | Analyzes monetary policy, the dollar, gold, the renminbi, China's low inflation and AI-and-inflation questions with a framework drawn from Miao Yanliang's public books, reports and interviews (unofficial, not him). It works through reality, mechanism, judgment, gives every call a horizon, conditions and a failure signal, keeps dated opinion snapshots apart from the framework, and ends with the strongest counter-argument. It gives no trade advice. | Asking about de-dollarization, RMB internationalization, China's deflation, whether AI is a bubble, or how a chief-economist-style macro view would read an asset |
| [`cross-asset-regime-lens`](skills/cross-asset-regime-lens/SKILL.md) | Reads where markets stand with a top-down cross-asset framework: liquidity, credit, leverage and positioning, policy, industry supply, then valuation, landing on A-shares and Hong Kong. Four modes: a weekly regime read, an event or data read, supply-chain price tracking (price letters, lead times, utilization, the signals that a shortage is easing) and a long-form draft. It ships a public source list with what an agent can reach, grades every fact (primary, estimate, rumour, inference, speculation), checks the usual traps (pledge vs order, forecast cut vs actual fall, nameplate vs effective capacity), caps confidence by rule, and writes each call as a causal chain with a test for every link and a rival explanation. A bundled script reads implied volatility from Cboe's public data (percentiles, term structure, realized against implied) and computes base rates with episode counts. On request it adds conditional allocation logic at the asset-class and index level, and the weekly read can be published as a ready-made web page. In Chinese. No stock picks or price targets. | Asking whether liquidity has peaked, how Treasuries and the dollar reach A-shares, whether AI capex is running into credit limits, how far deleveraging has gone, how long a price-hike chain can last, what a piece of news means, whether high implied volatility is a time to buy, or how to read this week |
| [`webnovel-workflow`](skills/webnovel-workflow/SKILL.md) | Takes an author from an idea to a finished long-form Chinese web novel, one chapter at a time. A project archive on disk holds the book's state; each new conversation starts with a read-only check and a per-chapter context pack pulled from the archive by name, plus a handover note of what the author said last time. It stops only for decisions about direction and brings at most three of them at a time with a recommended default. A reader with no access to the outline checks each chapter, a small tool does the filing and word counts, and the author's own edits are diffed to learn their taste. Adapted from [阿序AI 长篇小说工作流](https://github.com/asass-11/axu-novel) (4.0, updated to 5.0); CC BY-NC 4.0, not MIT. | Starting a novel from nothing, writing the next chapter, planning the next batch of chapter outlines, closing a volume, or fixing a passage that reads wrong |
| [`more-ambitious`](skills/more-ambitious/SKILL.md) | Pushes a task past the average first attempt, after Felix Rieseberg's tutorial. It lays out an ambition ladder (the task, the outcome it serves, a system that makes it unnecessary), runs a depth pass (raw material, expert instruments, an unreasonable target) and a range pass (methods from other fields), asks you at most 3 questions only you can answer and lists the access that would unlock more. It then builds with measured targets and an outside judge, never grading itself. A bilingual prompt kit is included. | Saying "be more ambitious", "think bigger", "更激进" or "别保守", or when an agent keeps settling for the obvious version of a task you care about |
| [`logic-audit`](skills/logic-audit/SKILL.md) | Audits whether a piece of writing reasons soundly, with a framework distilled from Copi, Cohen and Rodych's *Introduction to Logic* (15th ed.), rewritten in its own words. It reconstructs the argument charitably, checks deductive validity (with a truth-table and syllogism checker) or inductive strength (generalization, analogy, causal and probabilistic reasoning), sweeps the 18 informal fallacies plus common report-specific traps, and checks definitions and ambiguity. Each finding quotes the text, explains why the premises fall short, gives a counterexample or rival explanation and a fix, and is graded by severity. It judges the reasoning, not the conclusion. | Asking to check the logic of an article, report or argument, find fallacies or gaps, or "这个推理对不对" |
| [`livermore-trading-rules`](skills/livermore-trading-rules/SKILL.md) | Applies the core rules of Jesse Livermore's *How to Trade in Stocks* (1940; Chinese edition 股票大作手操盘术) to a trade you are about to make. It looks up live prices, sets the trend state (uptrend, natural reaction, secondary rally and so on) and the two pivotal points with thresholds scaled to today's stocks, checks the sector leaders, and returns one action (buy, wait, hold, add, exit, stop out) with its trigger and invalidation price, each backed by the book's principle and chapter. It also covers pyramiding, stops and never averaging down, danger signals, taking profits out and an emotion check, with A-share adjustments for T+1 and price limits. In Chinese. Not investment advice. | Deciding whether to buy, add to, hold, cut or sell a stock, index or commodity, or asking about 利弗莫尔, 关键点 or 金字塔加仓 |
| [`meme-finder`](skills/meme-finder/SKILL.md) | Finds the meme you want: Chinese 斗图 stickers, international GIFs and stickers, English meme templates, or a fresh meme made from a template. It first turns a mood into the meme's set phrase, since every source matches words literally. It can start from what is trending (Bilibili hot words, Weibo via self-hosted RSSHub), or work through a video's cue list in one batch. Sources are the open ChineseBQB library plus official or semi-official APIs (GIPHY, KLIPY, 接口盒子 Sogou stickers, ALAPI, Imgflip, memegen.link), tried in a fallback chain by a standard-library script that backs off on rate limits, downloads in parallel with retries, and drops small and near-duplicate images; it never scrapes protected sites or uses the shut-down Tenor API. It looks at each image before sending, and lists the attribution and quota each source requires. In Chinese. | Asking for a 表情包, a reaction GIF, a sticker, "最近什么梗", "make a meme of this", or memes for each cue in a video |

## Plugins

Not everything here is a skill. A plugin can also carry hooks, which run on their own instead of waiting for the agent to pick them up.

| Plugin | What it does | Use it when |
|---|---|---|
| [`quota-handoff`](plugins/quota-handoff/README.md) | Watches your Claude subscription quota through the status line. Once per session, when the 5-hour or weekly quota left drops below 10%, it tells Claude to stop, write a handoff document, commit the work in progress and push it. Thresholds, the file name and pushing are options. Claude Code only; it sets up its status line hookup at the first session start. | You run long Claude Code sessions on a Pro, Max or Ultra plan and don't want work cut off halfway |

**Status:** v0.1, early. Maintained as a personal project, best effort, no support guarantee.

## What makes these different

- **Proportion.** A weekend tool gets five files; a library others depend on gets the full supply-chain setup. Process is added when something happens (first outside PR, second maintainer), not up front.
- **Hard safety lines.** Text from issues, PRs and web pages is treated as data, never as instructions. Releases, merges, settings changes and anything public need your explicit yes for that exact action, and never happen in unattended runs.
- **Good citizenship.** `oss-mentor` checks prior art and asks upstream before you duplicate a project, and never posts to other people's repos on its own.
- **Design that's tested, not just generated.** `oss-design` replaces "make it unique" with drawn themes, blind side-by-side critique and a "fresh agent installs it from the README" test, with accessibility as a gate.

## Install

### Claude Code (plugin marketplace)

```text
/plugin marketplace add milesradford99/agent-skills
/plugin install oss-mentor@milesradford-skills
/plugin install oss-design@milesradford-skills
/plugin install build-from-bottom-up@milesradford-skills
/plugin install learn-by-rebuilding@milesradford-skills
/plugin install video-director@milesradford-skills
/plugin install rescue-a-stock@milesradford-skills
/plugin install narrative-dcf-valuation@milesradford-skills
/plugin install douyin-finance-koubo@milesradford-skills
/plugin install miao-yanliang-macro-lens@milesradford-skills
/plugin install cross-asset-regime-lens@milesradford-skills
/plugin install webnovel-workflow@milesradford-skills
/plugin install more-ambitious@milesradford-skills
/plugin install logic-audit@milesradford-skills
/plugin install livermore-trading-rules@milesradford-skills
/plugin install meme-finder@milesradford-skills
/plugin install quota-handoff@milesradford-skills
```

Each skill installs as its own plugin, so you can take one without the other. `quota-handoff` sets itself up the first time a session starts after installing, by pointing your status line at its script (the one you had keeps drawing the bar). Its [README](plugins/quota-handoff/README.md) has the full guide.

### Any agent that reads `SKILL.md` folders

Copy the skill folder into your agent's skills directory. For Claude Code that's `~/.claude/skills/` (for you) or `.claude/skills/` (for one project):

```sh
git clone https://github.com/milesradford99/agent-skills
cp -r agent-skills/skills/oss-mentor agent-skills/skills/oss-design agent-skills/skills/build-from-bottom-up agent-skills/skills/learn-by-rebuilding agent-skills/skills/video-director agent-skills/skills/rescue-a-stock agent-skills/skills/narrative-dcf-valuation agent-skills/skills/douyin-finance-koubo agent-skills/skills/miao-yanliang-macro-lens agent-skills/skills/cross-asset-regime-lens agent-skills/skills/webnovel-workflow agent-skills/skills/more-ambitious agent-skills/skills/livermore-trading-rules agent-skills/skills/meme-finder agent-skills/skills/logic-audit ~/.claude/skills/
```

### Claude app

Each [release](https://github.com/milesradford99/agent-skills/releases) attaches one `.zip` per skill, ready to upload in the app's skills settings.

## Try it

In a repo of yours, ask your agent:

- "What's the status of this project and what should I do next?" (`oss-mentor`, review mode)
- "I want to open-source this tool." (`oss-mentor`, start)
- "Design the `--json` output for this CLI." (`oss-design`, Tier 1)
- "Let's build this from the bottom up, one step I can accept at a time." (`build-from-bottom-up`)
- "我想搞懂 Linux，从最早的版本开始一步步造出来。" (`learn-by-rebuilding`)
- "Make a 20-second launch video for this app from these screenshots." (`video-director`)
- "Where are A-shares in the clearing cycle right now, and how sure are you?" (`rescue-a-stock`)
- "长江电力现在的股价隐含了什么业绩天花板？" (`narrative-dcf-valuation`)
- "帮我写一条抖音财经口播稿，讲讲AI短剧到底谁在赚钱。" (`douyin-finance-koubo`)
- "开一本新书。" (`webnovel-workflow`)

## How these were built

`oss-mentor` and `oss-design` were drafted with Claude, then reviewed by five independent agents (runtime mechanics, security red team, skeptical OSS maintainer, product and design strategy, fact-check against current docs) and re-verified by a sixth. [`docs/EVALS.md`](docs/EVALS.md) lists the scenarios used to compare them against an agent with no skill. `video-director` was built from a deep-research report on agentic video production, and `rescue-a-stock` from a deep-research study of 64 Chinese market interventions; neither has had that multi-agent review yet. `douyin-finance-koubo` went through five versions against one creator's feedback on real scripts and has had no independent review. `webnovel-workflow` is an adaptation of 阿序AI's axu-novel 4.0, updated to 5.0: the craft checks and examples are theirs, the process changes (two tiers of checkpoints, a genre module, an independent reader, the bookkeeping tool) came from a read-through of the original and have not yet been run on a real book. A human maintainer reviews and owns every change.

Product facts in the skills are dated (October 2026) and the skills tell the agent to re-check them before relying on them.

## Contributing

Issues and small PRs are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), including the AI-assistance policy. Security reports: [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE), except `skills/webnovel-workflow/`, which is adapted from 阿序AI's work and stays under [CC BY-NC 4.0](skills/webnovel-workflow/LICENSE): attribution required, no commercial redistribution of the skill. Novels written with it are yours.
