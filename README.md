# 策略基因数据库框架

本仓库提供策略研发数据库的目录结构、字段定义、结构校验和虚构示例，供团队评估、复现和扩展。

仓库只包含框架内容。实际策略、因子、运行记录、绩效读数、规则阈值、本机路径和访问凭据均不包含在内。`examples/` 与 `templates/` 中的所有名称、数字、记录号和路径均为占位示例。

## 框架概览

```text
想法 → 探索卡 → 冻结 → 因子档 → 策略档
                        ↓
                   运行流水与教训账
```

- 因子档记录信号推导、数据来源、逻辑确认、引擎校验和参数扫描。
- 策略档记录因子清单、组合逻辑、止盈止损和执行配置。
- 运行流水保存每次引擎运行的参数、指纹和读数。
- 教训账保存有证据的结论，证据以记录号或文件节指针引用。
- 规则库保存可计算规则和阈值；阈值未定时进入待拍板。
- 数据档案保存输入数据的位置、指纹、覆盖范围和口径。
- 总索引、注册表和引用关系由工具生成，不手工修改。

## 目录结构

```text
strategy-gene-db-framework/
├── README.md
├── docs/                     字段说明、工作流程和公开边界
├── schema/                   因子、策略、账本、档案和规则的结构校验
├── examples/                 全部标准字段的虚构示例
├── templates/                因子档和策略档空白模板
└── tools/                    示例校验工具和集成测试
```

## 字段示例索引

| 实体 | 示例文件 | 字段说明 |
|---|---|---|
| 因子档 | `examples/factor.example.json` | `docs/02-因子档字段.md` |
| 策略档 | `examples/strategy.example.json` | `docs/03-策略档字段.md` |
| 探索卡 | `examples/exploration-card.example.json` | `docs/04-账本与档案字段.md` |
| 数据档案（文件） | `examples/data-archive-file.example.json` | `docs/04-账本与档案字段.md` |
| 数据档案（接口） | `examples/data-archive-api.example.json` | `docs/04-账本与档案字段.md` |
| 运行流水 | `examples/run-record.example.json` | `docs/04-账本与档案字段.md` |
| 教训账 | `examples/lesson.example.json` | `docs/04-账本与档案字段.md` |
| 规则库 | `examples/rules.example.json` | `docs/05-规则与阈值字段.md` |
| 本机配置 | `examples/db-config.example.json` | `docs/01-数据库结构.md` |
| 派生文件清单 | `examples/derived-files.example.json` | `docs/01-数据库结构.md` |
| 总索引 | `examples/index.example.json` | `docs/01-数据库结构.md` |
| 因子注册表 | `examples/registry.example.json` | `docs/01-数据库结构.md` |
| 因子引用关系 | `examples/consumers.example.json` | `docs/01-数据库结构.md` |
| 策略引用关系 | `examples/strategy-map.example.json` | `docs/01-数据库结构.md` |
| 代码漂移 | `examples/code-drift.example.json` | `docs/01-数据库结构.md` |
| 审计账 | `examples/audit-log.example.json` | `docs/01-数据库结构.md` |
| 归档墓碑 | `examples/archive-tombstone.example.json` | `docs/01-数据库结构.md` |
| 完整性缺口 | `examples/section-gaps.example.json` | `docs/01-数据库结构.md` |

## 校验示例

需要 Python 3.12 或更高版本。示例校验只使用 Python 标准库。

```bash
python tools/validate_examples.py
python -m unittest discover -s tools/tests -v
```

校验内容：

1. 所有示例文件能够解析为 JSON。
2. 因子档和策略档包含结构要求的必备节。
3. 探索卡的依据只包含“有数据支撑的”和“仅猜想的”两栏。
4. 运行流水包含参数、窗口、代码指纹、底盘指纹和数据代次。
5. 教训账的适用条件包含七项。
6. 规则阈值包含值、状态、出处和说明。
7. 示例不包含真实访问凭据或本机绝对路径。

## 推荐使用顺序

1. 阅读 `docs/01-数据库结构.md`，确定目录和职责。
2. 阅读对应实体的字段说明。
3. 复制 `templates/` 中的模板建立新档。
4. 使用 `examples/` 核对字段写法和类型。
5. 接入本地写入闸门、审计账和版本控制。
6. 运行示例校验和集成测试。

## 公开边界

本仓库不提供实际策略数据，也不提供生产环境连接配置。接入实际数据前，应在私有环境中完成数据档案、访问权限、审计账和备份配置。
