# Expert instruments, judges and medium jumps

Read this during the depth pass (Step 2, question 3) and the range pass ("Change the medium"). Each row: the reflex an average attempt reaches for, what a top professional uses instead, and an outside judge that isn't the model. Install what's missing; a tool you can't install is an item for the access list.

## Depth: instruments and judges

| Deliverable | Average reflex | Expert instruments | Outside judge |
|---|---|---|---|
| Business review, KPI report | Markdown table of this quarter vs last | Raw event or transaction export loaded into DuckDB/SQLite; cohort and retention tables; regression or survival model (statsmodels, lifelines); variance decomposition | Backtest: would it have flagged last year's known problems earlier? Held-out quarter |
| Churn, conversion, growth question | "Likely causes" in prose | Customer-level logs, survival analysis, uplift or causal models, a simulation of customers that reproduces the past year | Prediction on a held-out period; the belief reproduced (or not) from raw data |
| Performance ("make it faster") | Guess and tweak | Profiler and flame graph, tracing, Lighthouse/WebPageTest, load testing (k6), bundle analysis | Benchmark against the written target, same machine, repeated runs |
| Crash or flaky bug | Read the stack trace, patch | Crash-report export, version-to-commit map, bisect, sanitizers, reproduction on each OS/VM, fuzzing | Reproduction before and after; regression test; crash rate in the next release |
| Investment or valuation memo | Summary of news and ratios | Filings and raw financial statements, a model (DCF, reverse DCF, scenarios), price history, peer data | Out-of-sample check of the thesis on past periods; a red-team memo from fresh context |
| Research summary | Paraphrase of abstracts | Full texts and datasets, citation graph, re-running the paper's analysis where data is public | Reproduction of a key number; a fresh reviewer who sees only the sources |
| Design, layout, interior | Text description or mood board | Real renderer (Blender, Figma), measured dimensions, lighting and materials | Render or prototype shown to the user or a test audience |
| Writing for an audience | Draft from memory | The audience's own words (reviews, tickets, comments), readability and lint tools, cut-down drafts | Cold read by a fresh reviewer for drop-off and takeaway; A/B where possible |
| Policy or process change | Recommendation list | A simulation or model of the process on historical data | Run beside the current process for a period |

## Existence proofs

Before fixing a target, search for the best known result on a comparable problem and write it next to the target: a published benchmark, a record, a case study, a competitor's number, an open-source project that already does it. If nothing comparable exists, say so; the target then rests on first principles (show the calculation).

## Range: medium jumps

Ask what the deliverable would look like made with another field's tool:

- Report → interactive data page, or a short narrated video of the one story the data supports.
- Plan or policy → simulation the user can change inputs on.
- Layout, product or space → 3D render (Blender) or a physical-scale mock.
- Pitch → motion design and audio, not only slides.
- Spreadsheet model → a small app with scenarios and sensitivity sliders.
- Process → an automated loop with alerts (altitude L2) instead of a document about the process.

Only jump when the new medium serves the verbs from "nouns to verbs"; a 3D render nobody needs is decoration.
