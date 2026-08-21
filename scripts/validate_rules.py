#!/usr/bin/env python3
"""Prometheus 告警规则校验脚本。

校验 rules/ 目录下所有规则文件：
  1. YAML 语法合法性
  2. groups/alerts 结构完整性
  3. 告警名称全局唯一性
  4. expr 表达式非空、括号/花括号匹配
  5. labels.severity 取值合法
  6. annotations.summary 与 description 必填

用法:
    python scripts/validate_rules.py            # 校验 rules/ 目录
    python scripts/validate_rules.py -v         # 输出每条规则明细
    python scripts/validate_rules.py --dir path # 校验指定目录
"""

import argparse
import re
import sys
from pathlib import Path

import yaml

VALID_SEVERITIES = {"critical", "warning", "info"}

REQUIRED_ANNOTATIONS = ("summary", "description")


class RuleError(Exception):
    pass


def check_expr(expr: str) -> None:
    """基础 PromQL 表达式检查：非空、括号匹配。"""
    if not expr or not expr.strip():
        raise RuleError("expr 为空")
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    in_string = False
    quote = ""
    for ch in expr:
        if in_string:
            if ch == quote:
                in_string = False
            continue
        if ch in ('"', "'"):
            in_string = True
            quote = ch
        elif ch in "([{":
            stack.append(ch)
        elif ch in ")]}":
            if not stack or stack[-1] != pairs[ch]:
                raise RuleError(f"expr 括号不匹配: {expr.strip()[:60]}...")
            stack.pop()
    if stack:
        raise RuleError(f"expr 括号不匹配: {expr.strip()[:60]}...")
    if in_string:
        raise RuleError(f"expr 存在未闭合字符串: {expr.strip()[:60]}...")


def validate_file(path: Path, seen_names: dict, verbose: bool) -> list:
    errors = []
    rule_count = 0
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        return [f"{path.name}: YAML 解析失败: {e}"], 0

    if not isinstance(data, dict) or "groups" not in data:
        return [f"{path.name}: 缺少顶层 'groups' 字段"], 0

    for group in data["groups"]:
        gname = group.get("name", "<unnamed>")
        if not gname or not isinstance(gname, str):
            errors.append(f"{path.name}: group 名称为空")
            continue
        for alert in group.get("rules", []):
            if "alert" not in alert:
                errors.append(f"{path.name}/{gname}: 存在 recording rule 或缺失 'alert' 字段的条目")
                continue
            rule_count += 1
            aname = alert["alert"]
            location = f"{path.name}/{gname}/{aname}"

            if seen_names.get(aname, path.name) != path.name and aname in seen_names:
                errors.append(f"{location}: 告警名称重复 (已在 {seen_names[aname]} 中定义)")
            else:
                seen_names.setdefault(aname, path.name)

            if not re.match(r"^[A-Z][A-Za-z0-9]*$", aname):
                errors.append(f"{location}: 告警名称不符合大驼峰规范")

            try:
                check_expr(alert.get("expr", ""))
            except RuleError as e:
                errors.append(f"{location}: {e}")

            labels = alert.get("labels", {})
            if "severity" not in labels:
                errors.append(f"{location}: 缺少 labels.severity")
            elif labels["severity"] not in VALID_SEVERITIES:
                errors.append(
                    f"{location}: severity={labels['severity']} 不合法，"
                    f"可选值: {sorted(VALID_SEVERITIES)}"
                )

            annotations = alert.get("annotations", {})
            for field in REQUIRED_ANNOTATIONS:
                if field not in annotations or not str(annotations[field]).strip():
                    errors.append(f"{location}: 缺少 annotations.{field}")

            if verbose:
                print(f"  [OK] {location}")

    return errors, rule_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Prometheus 告警规则校验")
    parser.add_argument("--dir", default="rules", help="规则目录 (默认: rules)")
    parser.add_argument("-v", "--verbose", action="store_true", help="输出每条规则明细")
    args = parser.parse_args()

    rule_dir = Path(args.dir)
    if not rule_dir.is_dir():
        print(f"错误: 目录不存在: {rule_dir}")
        return 2

    files = sorted(rule_dir.glob("*.yml")) + sorted(rule_dir.glob("*.yaml"))
    if not files:
        print(f"错误: {rule_dir} 下没有规则文件")
        return 2

    print(f"开始校验 {len(files)} 个规则文件...\n")
    seen_names: dict = {}
    total_rules = 0
    all_errors = []

    for path in files:
        if args.verbose:
            print(f"检查 {path.name}:")
        errors, count = validate_file(path, seen_names, args.verbose)
        all_errors.extend(errors)
        total_rules += count
        status = "PASS" if not errors else "FAIL"
        print(f"  {path.name}: {status} ({count} 条规则)")

    print(f"\n共校验 {total_rules} 条告警规则")
    if all_errors:
        print(f"\n发现 {len(all_errors)} 个问题:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("全部校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
