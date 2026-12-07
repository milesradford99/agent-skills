# Example: one step, as log and as card

From Wastebook (an infinite single-page editor, grown in 30 steps), step 8: nesting. The project is in Chinese, so the card is too.

## What was presented (the log used as the card)

About 13 KB: the scene, nine numbered changes with code, three paragraphs of reasoning, a full command transcript, red and green test output with 13 test names, and a nine-row decision table. Most rows were "cost to change: low". The person replied "通过，下一步". Their real engagement came afterward, in their own questions: does `move after` a child make the block a child? Can this structure support loading by what's on screen? Folding?

Everything in it was true and worth keeping. It belonged in the log.

## The card it should have been

> **第 8 步：一句话可以挂在另一句下面**
>
> 以前"给 Codex 派了任务"和后面两句补充只能写成三句平级的话，看不出后两句在说第一句。现在可以缩进、移动，子句跟着父句走。
>
> **自己看**：`wb move <短码> --under <另一句>`，然后 `wb tail`，看到缩进；再试 `wb move <父句> --under <它的子句>`，会被拒绝。
>
> **证据**：嵌套的 11 个测试改前全红（`CycleError` 不存在），改后 51 个全绿。删掉防成环的触发器后，两句互相挂着、一起从页面消失。所以这条规则放在数据库里守。
>
> **值得你看的两个决定**
> - 子句指向父句（`parent_id`），而不是父句记子句清单。清单会让两台设备往同一父句下写时撞车。以后改要迁移全部数据。
> - 移动和改文字共用一个版本号。两个窗口一个挪、一个改同一句会算冲突；单人很少碰到，分开要重做第 6 步。以后改，代价中等。
>
> 另有 7 个低代价的决定在日志里。
>
> **值得戳一下**：`move --after` 一个子句时，被移动的块会变成那个父句的子句。这符合你的直觉吗？
>
> **要你定的**：无。　完整日志：`docs/build-log/08-nesting.md`

## What changed between them

- The scene stayed; the nine numbered changes became one sentence.
- One action to see it, plus one that shows the guard working.
- Evidence trimmed to the lines that prove "wasn't true before, is now".
- Two decisions with real reversal cost; the other seven are counted and linked.
- "Worth poking at" points at exactly the question the person later asked on their own.
