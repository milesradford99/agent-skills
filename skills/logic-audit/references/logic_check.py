#!/usr/bin/env python3
"""Mechanical checks for the logic-audit skill. Standard library only.

Two subcommands:

  prop       Truth-table check of a propositional argument, or of whether a
             set of statements can all be true together.
               python3 logic_check.py prop "p -> q" "q" --then "p"
               python3 logic_check.py prop "p | q" "~p" --then "q"
               python3 logic_check.py prop "p -> q" "q -> ~p" "p"      # consistency
             Operators: ~ (not), & (and), | (or), -> (if...then), <-> (iff),
             parentheses. Variables are letters/digits/underscores.
             Precedence, high to low: ~  &  |  ->  <->. -> groups to the right.

  syllogism  Checks a standard-form categorical syllogism given as mood-figure,
             e.g. AOO-2, against the six rules (Boolean reading by default).
               python3 logic_check.py syllogism EAE-1
               python3 logic_check.py syllogism AAI-1 --aristotelian
             --list prints every valid form under the chosen reading.

Add --json to either subcommand for machine-readable output.
Exit status: 0 when the check ran (whatever the verdict), 2 on bad input.
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys

MAX_VARS = 16

# ---------------------------------------------------------------- propositional

TOKEN_RE = re.compile(r"\s*(<->|->|[~&|()]|[A-Za-z_][A-Za-z0-9_]*)")


class ParseError(ValueError):
    pass


def tokenize(text: str) -> list[str]:
    pos, out = 0, []
    text = text.strip()
    while pos < len(text):
        m = TOKEN_RE.match(text, pos)
        if not m:
            raise ParseError(f"无法识别的字符：{text[pos:pos + 10]!r}（可用 ~ & | -> <-> 和括号）")
        out.append(m.group(1))
        pos = m.end()
        while pos < len(text) and text[pos].isspace():
            pos += 1
    return out


def parse(text: str):
    """Return an AST: ('var', name) | ('not', a) | (op, a, b)."""
    tokens = tokenize(text)
    if not tokens:
        raise ParseError("空公式")
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take(expected=None):
        nonlocal pos
        tok = peek()
        if tok is None or (expected and tok != expected):
            raise ParseError(f"公式 {text!r} 不完整：缺少 {expected or '项'}")
        pos += 1
        return tok

    def iff():
        left = implies()
        while peek() == "<->":
            take()
            left = ("iff", left, implies())
        return left

    def implies():
        left = disj()
        if peek() == "->":
            take()
            return ("imp", left, implies())  # right-associative
        return left

    def disj():
        left = conj()
        while peek() == "|":
            take()
            left = ("or", left, conj())
        return left

    def conj():
        left = unary()
        while peek() == "&":
            take()
            left = ("and", left, unary())
        return left

    def unary():
        tok = peek()
        if tok == "~":
            take()
            return ("not", unary())
        if tok == "(":
            take()
            node = iff()
            take(")")
            return node
        if tok is None or tok in {")", "&", "|", "->", "<->"}:
            raise ParseError(f"公式 {text!r} 在 {tok or '结尾'} 处缺少变量")
        take()
        return ("var", tok)

    tree = iff()
    if pos != len(tokens):
        raise ParseError(f"公式 {text!r} 在 {tokens[pos]!r} 处多出内容")
    return tree


def variables(tree, acc=None) -> list[str]:
    acc = [] if acc is None else acc
    if tree[0] == "var":
        if tree[1] not in acc:
            acc.append(tree[1])
    else:
        for child in tree[1:]:
            variables(child, acc)
    return acc


def evaluate(tree, row: dict[str, bool]) -> bool:
    kind = tree[0]
    if kind == "var":
        return row[tree[1]]
    if kind == "not":
        return not evaluate(tree[1], row)
    a, b = evaluate(tree[1], row), evaluate(tree[2], row)
    if kind == "and":
        return a and b
    if kind == "or":
        return a or b
    if kind == "imp":
        return (not a) or b
    return a == b  # iff


def check_argument(premises: list[str], conclusion: str | None) -> dict:
    trees = [parse(p) for p in premises]
    concl = parse(conclusion) if conclusion is not None else None
    names: list[str] = []
    for t in trees + ([concl] if concl else []):
        variables(t, names)
    if len(names) > MAX_VARS:
        raise ParseError(f"变量太多（{len(names)} 个，上限 {MAX_VARS}），请拆分论证")
    rows = [dict(zip(names, vals)) for vals in itertools.product([True, False], repeat=len(names))]
    all_true = [r for r in rows if all(evaluate(t, r) for t in trees)]
    if concl is None:
        return {
            "mode": "consistency",
            "variables": names,
            "rows": len(rows),
            "consistent": bool(all_true),
            "witness": all_true[0] if all_true else None,
        }
    counter = [r for r in all_true if not evaluate(concl, r)]
    return {
        "mode": "validity",
        "variables": names,
        "rows": len(rows),
        "premise_rows": len(all_true),
        "valid": not counter,
        "counterexample": counter[0] if counter else None,
        "premises_inconsistent": not all_true,
    }


def fmt_row(row: dict[str, bool]) -> str:
    return " ".join(f"{k}={'T' if v else 'F'}" for k, v in row.items())


def describe_prop(res: dict) -> str:
    if res["mode"] == "consistency":
        if res["consistent"]:
            return f"相容：这些陈述可以同时为真，例如 {fmt_row(res['witness'])}。"
        return f"不相容：{res['rows']} 种真值组合里没有一种能让它们同时为真。"
    if res["valid"]:
        note = ""
        if res["premises_inconsistent"]:
            note = " 注意：前提彼此矛盾，任何结论都能“有效”推出，这个论证没有说服力。"
        return f"有效：前提全真的 {res['premise_rows']} 行里结论都为真（共 {res['rows']} 行）。{note}".rstrip()
    return f"无效：反例 {fmt_row(res['counterexample'])}，此时前提全真而结论为假。"


# ---------------------------------------------------------------- syllogism

# Which terms each proposition type distributes: (subject, predicate).
DISTRIBUTES = {"A": (True, False), "E": (True, True), "I": (False, False), "O": (False, True)}
# (major premise subject, predicate), (minor premise subject, predicate) per figure.
FIGURES = {
    1: (("M", "P"), ("S", "M")),
    2: (("P", "M"), ("S", "M")),
    3: (("M", "P"), ("M", "S")),
    4: (("P", "M"), ("M", "S")),
}
FORM_RE = re.compile(r"^\s*([AEIOaeio]{3})\s*-\s*([1-4])\s*$")
NEGATIVE = {"E", "O"}
UNIVERSAL = {"A", "E"}


def distributed(kind: str, subject: str, predicate: str) -> set[str]:
    subj, pred = DISTRIBUTES[kind]
    return {t for t, d in ((subject, subj), (predicate, pred)) if d}


def check_syllogism(form: str, aristotelian: bool = False) -> dict:
    m = FORM_RE.match(form)
    if not m:
        raise ParseError(f"格式应为 式-格，例如 AAA-1 或 EIO-3，收到 {form!r}")
    mood, figure = m.group(1).upper(), int(m.group(2))
    major, minor, concl = mood
    (maj_s, maj_p), (min_s, min_p) = FIGURES[figure]
    dist_premises = distributed(major, maj_s, maj_p) | distributed(minor, min_s, min_p)
    dist_concl = distributed(concl, "S", "P")
    violations: list[dict] = []

    def add(rule: int, name: str, why: str):
        violations.append({"rule": rule, "fallacy": name, "why": why})

    if "M" not in dist_premises:
        add(2, "中项不周延", "中项在两个前提里都只谈到了一部分，连不起大项和小项")
    if "P" in dist_concl and "P" not in dist_premises:
        add(3, "大项不当周延", "结论断定了全部大项，前提只谈到其中一部分")
    if "S" in dist_concl and "S" not in dist_premises:
        add(3, "小项不当周延", "结论断定了全部小项，前提只谈到其中一部分")
    neg_premises = sum(p in NEGATIVE for p in (major, minor))
    if neg_premises == 2:
        add(4, "排斥前提", "两个否定前提只说了排斥关系，推不出大小项之间的任何关系")
    if neg_premises >= 1 and concl not in NEGATIVE:
        add(5, "从否定前提推肯定结论", "有否定前提时，结论必须是否定的")
    if aristotelian:
        if neg_premises == 0 and concl in NEGATIVE:
            add(5, "从肯定前提推否定结论", "两个肯定前提只能支持肯定结论")
    elif major in UNIVERSAL and minor in UNIVERSAL and concl not in UNIVERSAL:
        add(6, "存在谬误", "两个全称前提不断定任何东西存在，特称结论却断定了存在")
    return {
        "form": f"{mood}-{figure}",
        "reading": "aristotelian" if aristotelian else "boolean",
        "valid": not violations,
        "violations": violations,
        "note": "规则1（四项）要看词项在原文中的意思是否一致，式-格本身查不出来。",
    }


def valid_forms(aristotelian: bool = False) -> list[str]:
    out = []
    for mood in itertools.product("AEIO", repeat=3):
        for fig in range(1, 5):
            form = "".join(mood) + f"-{fig}"
            if check_syllogism(form, aristotelian)["valid"]:
                out.append(form)
    return out


def describe_syllogism(res: dict) -> str:
    reading = "传统（亚里士多德）解释" if res["reading"] == "aristotelian" else "布尔解释"
    if res["valid"]:
        return f"{res['form']}：在{reading}下有效。{res['note']}"
    lines = [f"{res['form']}：在{reading}下无效。"]
    for v in res["violations"]:
        lines.append(f"  违反规则{v['rule']}（{v['fallacy']}）：{v['why']}")
    lines.append(res["note"])
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="logic-audit 的机械检查：真值表与三段论规则")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prop", help="命题逻辑：有效性或相容性")
    p.add_argument("premises", nargs="+", help="前提公式")
    p.add_argument("--then", dest="conclusion", help="结论公式；省略时检查前提能否同时为真")
    p.add_argument("--json", action="store_true")
    s = sub.add_parser("syllogism", help="直言三段论：六条规则")
    s.add_argument("form", nargs="?", help="式-格，如 AOO-2")
    s.add_argument("--aristotelian", action="store_true", help="全称命题也断定存在（传统解释）")
    s.add_argument("--list", action="store_true", help="列出所有有效式")
    s.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "prop":
            res = check_argument(args.premises, args.conclusion)
            print(json.dumps(res, ensure_ascii=False) if args.json else describe_prop(res))
        elif args.list:
            forms = valid_forms(args.aristotelian)
            print(json.dumps(forms) if args.json else f"{len(forms)} 个有效式：" + " ".join(forms))
        elif args.form:
            res = check_syllogism(args.form, args.aristotelian)
            print(json.dumps(res, ensure_ascii=False) if args.json else describe_syllogism(res))
        else:
            ap.error("syllogism 需要一个式-格，或用 --list")
    except ParseError as err:
        print(f"输入有误：{err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
