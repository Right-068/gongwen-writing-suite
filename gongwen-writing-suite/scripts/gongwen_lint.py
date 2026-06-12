#!/usr/bin/env python3
"""Heuristic local linting for Chinese official-document drafts."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


PLACEHOLDER_PATTERNS = [
    (r"【待(?:补|确认|核实)[^】]*】", "存在未清占位符"),
    (r"\[(?:待补|待确认|待核实|TODO)[^\]]*\]", "存在未清占位符"),
    (r"\bTODO\b", "存在 TODO"),
    (r"(?<![A-Za-z])X{2,}(?![A-Za-z])", "存在 XX 类占位符"),
]

MARKDOWN_PATTERNS = [
    (r"(?m)^#{1,6}\s+", "存在 Markdown 标题符号"),
    (r"(?m)^\s*[-*+]\s+", "存在 Markdown 列表符号"),
    (r"\*\*[^*]+\*\*", "存在 Markdown 加粗符号"),
    (r"```", "存在 Markdown 代码块符号"),
]

EMPTY_STYLE_TERMS = [
    "赋能",
    "抓手",
    "闭环",
    "多措并举",
    "持续发力",
    "再上新台阶",
    "行稳致远",
    "形成合力",
]

UNSUPPORTED_CLAIMS = [
    "全国首个",
    "行业领先",
    "全面完成",
    "取得显著成效",
    "得到一致好评",
]

APPROVAL_PHRASES = ["请批准", "请批复", "请予批准", "妥否，请批示", "妥否请批示"]


def add_issue(issues: list[dict[str, object]], level: str, message: str, line: int | None = None) -> None:
    item: dict[str, object] = {"level": level, "message": message}
    if line is not None:
        item["line"] = line
    issues.append(item)


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def lint(text: str, doc_type: str | None, formal: bool) -> list[dict[str, object]]:
    issues: list[dict[str, object]] = []

    if not text.strip():
        add_issue(issues, "error", "文稿为空")
        return issues

    for pattern, message in PLACEHOLDER_PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            add_issue(issues, "warning", message, line_number(text, match.start()))

    if formal:
        for pattern, message in MARKDOWN_PATTERNS:
            for match in re.finditer(pattern, text):
                add_issue(issues, "warning", message, line_number(text, match.start()))

    for term in EMPTY_STYLE_TERMS:
        for match in re.finditer(re.escape(term), text):
            add_issue(
                issues,
                "review",
                f"检查“{term}”是否有具体动作、责任或事实支撑",
                line_number(text, match.start()),
            )

    for claim in UNSUPPORTED_CLAIMS:
        for match in re.finditer(re.escape(claim), text):
            add_issue(
                issues,
                "review",
                f"核验强判断“{claim}”的依据和口径",
                line_number(text, match.start()),
            )

    normalized_type = (doc_type or "").lower()
    if normalized_type in {"report", "报告"}:
        for phrase in APPROVAL_PHRASES:
            if phrase in text:
                add_issue(issues, "error", f"报告中疑似夹带请示事项：“{phrase}”")

    if normalized_type in {"request", "请示"}:
        if not any(term in text for term in ["请示", "请批示", "请批复"]):
            add_issue(issues, "warning", "请示稿未发现明确的请示语")

    if normalized_type in {"letter", "函"} and "函" not in text[:200]:
        add_issue(issues, "warning", "函件标题附近未发现“函”")

    if normalized_type in {"notice", "通知"} and "通知" not in text[:200]:
        add_issue(issues, "warning", "通知标题附近未发现“通知”")

    nonempty_lines = [line.strip() for line in text.splitlines() if line.strip()]
    if nonempty_lines and len(nonempty_lines[0]) > 70:
        add_issue(issues, "review", "首行较长，检查是否缺少独立标题", 1)

    if not re.search(r"20\d{2}年\d{1,2}月\d{1,2}日", text):
        add_issue(issues, "review", "未发现完整成文日期；确认当前文稿是否需要日期")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="本地启发式检查中文公文草稿")
    parser.add_argument("path", type=Path, help="UTF-8 文本或 Markdown 文件")
    parser.add_argument("--doc-type", help="文种，例如 report/报告、request/请示")
    parser.add_argument("--not-formal", action="store_true", help="不检查 Markdown 痕迹")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = parser.parse_args()

    try:
        text = args.path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(f"无法读取文件：{exc}", file=sys.stderr)
        return 2

    issues = lint(text, args.doc_type, formal=not args.not_formal)
    if args.json:
        print(json.dumps(issues, ensure_ascii=False, indent=2))
    elif not issues:
        print("未发现启发式问题。仍需人工复核事实、权限、程序和版式。")
    else:
        for issue in issues:
            location = f"第 {issue['line']} 行 " if "line" in issue else ""
            print(f"[{str(issue['level']).upper()}] {location}{issue['message']}")

    return 1 if any(issue["level"] == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
