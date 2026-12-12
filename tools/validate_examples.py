"""策略基因数据库框架示例校验。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import cast

CONDITION_KEYS = ("品种对", "周期", "窗口", "底盘", "成本口径", "参数范围", "数据代次")
FACTOR_REQUIRED = ("factor_name", "signal_spec", "data_source", "logic_confirm", "logic_verify", "sweep")
STRATEGY_REQUIRED = ("factor_files", "strategy_logic", "stop_mechanism", "execution")
RUN_REQUIRED = (
    "运行号",
    "时间",
    "写者",
    "对象类型",
    "对象",
    "用途",
    "参数",
    "窗口",
    "代码指纹",
    "逻辑指纹",
    "底盘指纹",
    "数据代次",
    "读数",
    "净值指纹",
    "来源",
)
THRESHOLD_REQUIRED = ("值", "状态", "出处", "说明")
RULE_REQUIRED = ("规则号", "名称", "性质", "适用", "条件", "成立则", "出处")
FREEZE_FIELDS = ("因果句", "证伪条件", "冻结判据", "留出区间")
SENSITIVE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Windows绝对路径", re.compile(r"(?i)[a-z]:[\\/](?:quant|users|program files)")),
    ("访问凭据", re.compile(r"(?i)\b(?:ghp_|github_pat_)[a-z0-9_]+")),
    ("真实记录号", re.compile(r"\b[RLE]\d{8}-\d{6}-[0-9a-f]{6}\b")),
)
TEXT_SUFFIXES = {".md", ".json", ".py", ".toml", ".yaml", ".yml", ".txt"}


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} 不是合法 JSON：{exc}") from exc


def as_object(value: object, context: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise TypeError(f"{context} 必须是对象")
    result: dict[str, object] = {}
    for key, item in cast(dict[object, object], value).items():
        if not isinstance(key, str):
            raise TypeError(f"{context} 的键必须是字符串")
        result[key] = item
    return result


def as_list(value: object, context: str) -> list[object]:
    if not isinstance(value, list):
        raise TypeError(f"{context} 必须是数组")
    return cast(list[object], value)


def require_keys(value: dict[str, object], keys: tuple[str, ...], context: str) -> None:
    missing = [key for key in keys if key not in value]
    if missing:
        raise ValueError(f"{context} 缺字段：{'、'.join(missing)}")


def validate_factor(value: object) -> None:
    document = as_object(value, "因子档")
    require_keys(document, FACTOR_REQUIRED, "因子档")
    signal_spec = as_object(document["signal_spec"], "signal_spec")
    require_keys(signal_spec, ("输入序列", "中间量推导", "输出信号", "预期目标"), "signal_spec")
    data_source = as_object(document["data_source"], "data_source")
    require_keys(data_source, ("class",), "data_source")
    logic_confirm = as_object(document["logic_confirm"], "logic_confirm")
    require_keys(logic_confirm, ("status",), "logic_confirm")
    logic_verify = as_object(document["logic_verify"], "logic_verify")
    require_keys(logic_verify, ("status",), "logic_verify")
    sweep = as_object(document["sweep"], "sweep")
    require_keys(sweep, ("status", "factor"), "sweep")


def validate_strategy(value: object) -> None:
    document = as_object(value, "策略档")
    require_keys(document, STRATEGY_REQUIRED, "策略档")
    factor_files = as_object(document["factor_files"], "factor_files")
    require_keys(factor_files, ("唯一因子集合",), "factor_files")
    as_list(factor_files["唯一因子集合"], "factor_files.唯一因子集合")
    for section in ("strategy_logic", "stop_mechanism", "execution"):
        block = as_object(document[section], section)
        require_keys(block, ("status",), section)


def validate_exploration_card(value: object) -> None:
    document = as_object(value, "探索卡")
    require_keys(document, ("探索号", "假设", "依据", "适用条件", "冻结状态", "冻结后才填"), "探索卡")
    basis = as_object(document["依据"], "依据")
    if set(basis) != {"有数据支撑的", "仅猜想的"}:
        raise ValueError("依据必须且只能包含有数据支撑的和仅猜想的")
    as_list(basis["有数据支撑的"], "依据.有数据支撑的")
    as_list(basis["仅猜想的"], "依据.仅猜想的")
    conditions = as_object(document["适用条件"], "适用条件")
    require_keys(conditions, CONDITION_KEYS, "适用条件")
    freeze = as_object(document["冻结后才填"], "冻结后才填")
    require_keys(freeze, FREEZE_FIELDS, "冻结后才填")


def validate_data_archive(value: object) -> None:
    document = as_object(value, "数据档案")
    require_keys(
        document,
        (
            "数据名",
            "种类",
            "格式",
            "日期未解析行数",
            "口径说明",
            "指纹方式",
            "使用者",
            "变更记录",
            "登记时间",
            "更新时间",
        ),
        "数据档案",
    )
    users = as_object(document["使用者"], "使用者")
    require_keys(users, ("因子", "策略"), "使用者")
    as_list(users["因子"], "使用者.因子")
    as_list(users["策略"], "使用者.策略")
    as_list(document["变更记录"], "变更记录")


def validate_run_record(value: object) -> None:
    document = as_object(value, "运行流水")
    require_keys(document, RUN_REQUIRED, "运行流水")
    vintage = as_object(document["数据代次"], "数据代次")
    require_keys(vintage, ("行情截至日", "日频帧指纹", "输入文件"), "数据代次")
    as_list(vintage["输入文件"], "数据代次.输入文件")


def validate_lesson(value: object) -> None:
    document = as_object(value, "教训账")
    require_keys(
        document,
        (
            "教训号",
            "版本",
            "登记时间",
            "写者",
            "对象",
            "问题",
            "主张",
            "否决层级",
            "检验层级",
            "否决类别",
            "适用条件",
            "已验证范围",
            "未验证范围",
            "证据",
            "复活条件",
            "状态",
        ),
        "教训账",
    )
    conditions = as_object(document["适用条件"], "适用条件")
    require_keys(conditions, CONDITION_KEYS, "适用条件")
    evidence = as_list(document["证据"], "证据")
    for item in evidence:
        pointer = as_object(item, "证据项")
        require_keys(pointer, ("角色", "出处"), "证据项")
    revival = as_object(document["复活条件"], "复活条件")
    require_keys(revival, ("内容",), "复活条件")


def validate_rules(value: object) -> None:
    document = as_object(value, "规则库")
    require_keys(document, ("阈值", "规则", "仅声明不可自动核的纪律"), "规则库")
    thresholds = as_object(document["阈值"], "阈值")
    for name, raw_threshold in thresholds.items():
        threshold = as_object(raw_threshold, f"阈值.{name}")
        require_keys(threshold, THRESHOLD_REQUIRED, f"阈值.{name}")
    rules = as_list(document["规则"], "规则")
    for raw_rule in rules:
        rule = as_object(raw_rule, "规则项")
        require_keys(rule, RULE_REQUIRED, "规则项")
    disciplines = as_list(document["仅声明不可自动核的纪律"], "仅声明不可自动核的纪律")
    for raw_discipline in disciplines:
        discipline = as_object(raw_discipline, "纪律项")
        require_keys(discipline, ("条目", "出处", "说明"), "纪律项")


def validate_audit_log(value: object) -> None:
    document = as_object(value, "审计账")
    require_keys(document, ("ts", "actor", "section", "action", "reason", "result"), "审计账")


def validate_tombstone(value: object) -> None:
    document = as_object(value, "归档墓碑")
    require_keys(document, ("ts", "kind", "name", "reason", "actor", "执行频率", "原路径"), "归档墓碑")


def validate_section_gaps(value: object) -> None:
    document = as_object(value, "完整性缺口")
    require_keys(document, ("factors", "strategies"), "完整性缺口")
    for key in ("factors", "strategies"):
        entries = as_object(document[key], key)
        for name, raw_missing in entries.items():
            as_list(raw_missing, f"{key}.{name}")


def validate_sensitive_text(path: Path, text: str) -> None:
    for label, pattern in SENSITIVE_PATTERNS:
        if pattern.search(text):
            raise ValueError(f"{path} 包含{label}")


def validate_sensitive_tree(root: Path) -> None:
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name != ".gitignore":
            continue
        validate_sensitive_text(path, path.read_text(encoding="utf-8"))


def validate_repository(root: Path) -> None:
    if not root.is_dir():
        raise ValueError(f"仓库目录不存在：{root}")
    examples = root / "examples"
    for path in sorted(examples.glob("*.json")):
        load_json(path)
    for path in sorted((root / "schema").glob("*.json")):
        load_json(path)
    validate_factor(load_json(examples / "factor.example.json"))
    validate_strategy(load_json(examples / "strategy.example.json"))
    validate_exploration_card(load_json(examples / "exploration-card.example.json"))
    validate_data_archive(load_json(examples / "data-archive-file.example.json"))
    validate_data_archive(load_json(examples / "data-archive-api.example.json"))
    validate_run_record(load_json(examples / "run-record.example.json"))
    validate_lesson(load_json(examples / "lesson.example.json"))
    validate_rules(load_json(examples / "rules.example.json"))
    validate_audit_log(load_json(examples / "audit-log.example.json"))
    validate_tombstone(load_json(examples / "archive-tombstone.example.json"))
    validate_section_gaps(load_json(examples / "section-gaps.example.json"))
    validate_factor(load_json(root / "templates" / "factor.template.json"))
    validate_strategy(load_json(root / "templates" / "strategy.template.json"))
    validate_sensitive_tree(root)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    try:
        validate_repository(root)
    except (OSError, ValueError) as exc:
        print(f"校验失败：{exc}")
        return 1
    print("示例校验通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
