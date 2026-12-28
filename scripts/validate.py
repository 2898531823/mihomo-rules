#!/usr/bin/env python3
"""校验 rules/*.yaml 规则集与示例配置，不依赖第三方库。"""

from __future__ import annotations

import ipaddress
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = ROOT / "rules"
EXAMPLE_CONFIG = ROOT / "examples" / "mihomo-config.yaml"

SUPPORTED_RULE_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "DOMAIN-REGEX",
    "DOMAIN-WILDCARD",
    "IP-CIDR",
    "IP-CIDR6",
    "IP-ASN",
    "GEOIP",
    "GEOSITE",
    "PROCESS-NAME",
    "PROCESS-PATH",
    "DST-PORT",
    "SRC-PORT",
    "NETWORK",
    "IN-USER",
    "IN-NAME",
}

RULE_LINE = re.compile(r"^  -\s+(.+?)\s*$")


def parse_rule_file(path: Path) -> tuple[list[str], list[str]]:
    """返回 (规则列表, 错误列表)。"""
    rules: list[str] = []
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    payload_seen = False
    for lineno, raw in enumerate(lines, 1):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not payload_seen:
            if stripped == "payload:":
                payload_seen = True
                continue
            errors.append(f"{path.name}:{lineno}: 第一条有效行应为 'payload:'，实际为 {stripped!r}")
            break
        match = RULE_LINE.match(line)
        if not match:
            errors.append(f"{path.name}:{lineno}: 无法解析的规则行：{stripped!r}")
            continue
        rules.append(match.group(1))

    if not payload_seen:
        errors.append(f"{path.name}: 缺少 payload: 段")
    elif not rules:
        errors.append(f"{path.name}: payload 为空")
    return rules, errors


def validate_rule(path: Path, rule: str) -> str | None:
    parts = [p.strip() for p in rule.split(",")]
    if len(parts) < 2:
        return "规则字段不足，应为 类型,值[,选项]"
    rule_type, value = parts[0], parts[1]
    options = parts[2:]

    if rule_type not in SUPPORTED_RULE_TYPES:
        return f"不支持的规则类型 {rule_type!r}"
    if not value:
        return "规则值为空"
    for opt in options:
        if opt not in {"no-resolve", "src"}:
            return f"未知规则选项 {opt!r}"

    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"}:
        if any(ch in value for ch in " \t/:"):
            return f"域名规则包含非法字符：{value!r}"
        if value.startswith(".") or value.endswith("."):
            return f"域名规则不应以点开头或结尾：{value!r}"
        if rule_type == "DOMAIN-SUFFIX" and "*" in value:
            return f"DOMAIN-SUFFIX 不支持通配符：{value!r}"
    elif rule_type in {"IP-CIDR", "IP-CIDR6"}:
        try:
            network = ipaddress.ip_network(value, strict=True)
        except ValueError as exc:
            return f"无效的 CIDR {value!r}: {exc}"
        if rule_type == "IP-CIDR" and network.version != 4:
            return f"IP-CIDR 应为 IPv4：{value!r}"
        if rule_type == "IP-CIDR6" and network.version != 6:
            return f"IP-CIDR6 应为 IPv6：{value!r}"
    elif rule_type in {"DST-PORT", "SRC-PORT"}:
        if not (value.isdigit() and 1 <= int(value) <= 65535):
            return f"无效端口：{value!r}"
    return None


def validate_rule_files() -> tuple[dict[str, int], list[str]]:
    stats: dict[str, int] = {}
    errors: list[str] = []
    files = sorted(RULES_DIR.glob("*.yaml"))
    if not files:
        errors.append(f"未找到规则文件：{RULES_DIR}")
        return stats, errors

    for path in files:
        rules, file_errors = parse_rule_file(path)
        errors.extend(file_errors)
        seen: set[str] = set()
        for rule in rules:
            if rule in seen:
                errors.append(f"{path.name}: 重复规则 {rule!r}")
            seen.add(rule)
            problem = validate_rule(path, rule)
            if problem:
                errors.append(f"{path.name}: {rule!r} -> {problem}")
        stats[path.name] = len(rules)
    return stats, errors


def validate_example_config(rule_files: set[str]) -> list[str]:
    errors: list[str] = []
    if not EXAMPLE_CONFIG.exists():
        return errors
    text = EXAMPLE_CONFIG.read_text(encoding="utf-8")

    provider_urls = re.findall(r"url:\s*\"?https?://[^\s\"]+/rules/([A-Za-z0-9._-]+\.yaml)\"?", text)
    provider_names = re.findall(r"^  ([A-Za-z0-9_-]+):\s*$", text, flags=re.MULTILINE)
    rule_set_names = re.findall(r"RULE-SET,([A-Za-z0-9_-]+),", text)

    for url_file in provider_urls:
        if url_file not in rule_files:
            errors.append(f"示例配置引用了不存在的规则文件：{url_file}")
    for name in rule_set_names:
        if name not in provider_names:
            errors.append(f"示例配置 RULE-SET 未定义对应 rule-provider：{name}")
    return errors


def main() -> int:
    stats, errors = validate_rule_files()
    errors.extend(validate_example_config(set(stats)))

    if errors:
        print("校验失败：", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    total = sum(stats.values())
    print(f"校验通过：{len(stats)} 个规则文件，共 {total} 条规则")
    for name in sorted(stats):
        print(f"  - {name}: {stats[name]} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
