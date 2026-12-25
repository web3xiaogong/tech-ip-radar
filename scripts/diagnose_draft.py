"""诊断内容草稿：读取 markdown 文件，跑失败模式引擎，输出诊断报告。

用法:
  python scripts/diagnose_draft.py drafts/my_post.md
  python scripts/diagnose_draft.py drafts/my_post.md --platform zhihu
  python scripts/diagnose_draft.py drafts/my_post.md --platform bilibili
  python scripts/diagnose_draft.py --text "直接输入内容"
"""
import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.failure_engine import FailureEngine

SEVERITY_ICON = {
    "critical": "[!!!]",
    "high": "[!! ]",
    "medium": "[ ! ]",
    "low": "[   ]",
}

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def read_draft(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def print_report(text: str, platform: str | None, diagnoses: list):
    print("=" * 60)
    print("  内容诊断报告")
    print("=" * 60)
    print(f"  字数: {len(text)}")
    print(f"  平台: {platform or '通用'}")
    print(f"  检出问题: {len(diagnoses)} 个")
    print("=" * 60)

    if not diagnoses:
        print("\n  [PASS] 未检出失败模式，内容结构健康。\n")
        return

    # Sort by severity
    sorted_d = sorted(diagnoses, key=lambda d: SEVERITY_ORDER.get(d.level, 9))

    for i, d in enumerate(sorted_d, 1):
        icon = SEVERITY_ICON.get(d.level, "[?  ]")
        print(f"\n  {icon} [{d.risk_code}] {d.name}")
        print(f"     严重性: {d.level}")
        print(f"     原因: {d.reason}")
        print(f"     修复: {d.fix_suggestion}")

    # Summary
    print("\n" + "-" * 60)
    by_level = {}
    for d in diagnoses:
        by_level.setdefault(d.level, []).append(d.risk_code)
    print("  汇总:")
    for level in ["critical", "high", "medium", "low"]:
        if level in by_level:
            codes = ", ".join(by_level[level])
            icon = SEVERITY_ICON[level]
            print(f"    {icon} {level}: {codes}")

    # Fix order hint
    content_failures = {d.risk_code for d in diagnoses if d.risk_code in ("F1", "F2", "F3", "F4")}
    platform_failures = {d.risk_code for d in diagnoses if d.risk_code in ("F7", "F8", "F9", "F10")}
    if content_failures and platform_failures:
        print(f"\n  [WARN] 同时存在内容结构问题({', '.join(sorted(content_failures))})")
        print(f"         和平台机制问题({', '.join(sorted(platform_failures))})")
        print("         -> 先修内容结构，再优化平台策略")

    print()


def main():
    parser = argparse.ArgumentParser(description="诊断内容草稿的失败模式")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("file", nargs="?", help="Markdown 草稿文件路径")
    group.add_argument("--text", "-t", help="直接输入内容文本")
    parser.add_argument("--platform", "-p", choices=["zhihu", "bilibili", "x", "xiaohongshu"],
                        help="目标发布平台")
    args = parser.parse_args()

    if args.text:
        text = args.text
    else:
        if not os.path.exists(args.file):
            print(f"错误: 文件不存在 — {args.file}")
            sys.exit(1)
        text = read_draft(args.file)

    engine = FailureEngine()
    diagnoses = engine.run_diagnosis(text, platform=args.platform)
    print_report(text, args.platform, diagnoses)


if __name__ == "__main__":
    main()
