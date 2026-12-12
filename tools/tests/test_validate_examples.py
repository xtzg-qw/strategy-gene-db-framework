from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.validate_examples import (
    as_object,
    load_json,
    validate_audit_log,
    validate_exploration_card,
    validate_factor,
    validate_lesson,
    validate_repository,
    validate_run_record,
    validate_section_gaps,
    validate_sensitive_text,
    validate_tombstone,
)

ROOT = Path(__file__).resolve().parents[2]


class ValidateExamplesTests(unittest.TestCase):
    def test_repository_examples_pass(self) -> None:
        validate_repository(ROOT)

    def test_factor_missing_section_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "factor.example.json"), "因子示例")
        document.pop("sweep")
        with self.assertRaisesRegex(ValueError, "sweep"):
            validate_factor(document)

    def test_run_record_missing_fingerprint_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "run-record.example.json"), "运行示例")
        document.pop("代码指纹")
        with self.assertRaisesRegex(ValueError, "代码指纹"):
            validate_run_record(document)

    def test_lesson_missing_condition_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "lesson.example.json"), "教训示例")
        conditions = as_object(document["适用条件"], "适用条件")
        conditions.pop("窗口")
        document["适用条件"] = conditions
        with self.assertRaisesRegex(ValueError, "窗口"):
            validate_lesson(document)

    def test_exploration_card_extra_basis_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "exploration-card.example.json"), "探索卡示例")
        basis = as_object(document["依据"], "依据")
        basis["其他"] = []
        document["依据"] = basis
        with self.assertRaisesRegex(ValueError, "依据"):
            validate_exploration_card(document)

    def test_audit_log_missing_action_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "audit-log.example.json"), "审计账示例")
        document.pop("action")
        with self.assertRaisesRegex(ValueError, "action"):
            validate_audit_log(document)

    def test_tombstone_missing_reason_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "archive-tombstone.example.json"), "墓碑示例")
        document.pop("reason")
        with self.assertRaisesRegex(ValueError, "reason"):
            validate_tombstone(document)

    def test_section_gaps_invalid_type_rejected(self) -> None:
        document = as_object(load_json(ROOT / "examples" / "section-gaps.example.json"), "缺口示例")
        document["factors"] = "invalid"
        with self.assertRaisesRegex(TypeError, "factors"):
            validate_section_gaps(document)

    def test_sensitive_scan_rejects_absolute_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "示例.txt"
            path.write_text(str(Path("E:/") / "quant" / "example"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Windows绝对路径"):
                validate_sensitive_text(path, path.read_text(encoding="utf-8"))

    def test_invalid_json_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "不是合法 JSON"):
                load_json(path)


if __name__ == "__main__":
    unittest.main()
