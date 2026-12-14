# 金蝶云星空实施技能库

[English](README.en.md)

面向金蝶云·星空企业版实施人员的独立社区项目，包含[月末结账异常排查](skills/kingdee-month-end-triage/SKILL.md)和[物料 CSV 导入前检查](skills/kingdee-csv-preflight/SKILL.md)。示例均为虚构。本项目无金蝶官方背书。

## 开始使用

下载并解压项目，进入项目目录。离线工具需要 Python 3.9 或更新版本，无第三方依赖。

```sh
python -X utf8 tools/check_csv.py examples/material-valid.csv --rules examples/material-rules.json
python -X utf8 tools/check_csv.py examples/material-invalid.csv --rules examples/material-rules.json
python -m unittest discover -s tests -v
```

正常样例输出 `未发现异常`，退出码为 `0`。异常样例退出码为 `1`，输出如下（列由制表符分隔）。

| 原始行号 | 字段 | 异常原因 | 建议 |
| --- | --- | --- | --- |
| 2 | name | 必填值为空 | 补齐该字段 |
| 3 | code | 存在首尾空白 | 核对并移除首尾空白 |
| 3 | code | 编码重复（首次出现在第 2 行） | 核对两行并修正重复值 |

读取或结构错误的退出码为 `2`。实际使用时，将路径替换为本地 CSV 和按实际模板调整的 JSON 规则。工具只读，支持带或不带 BOM 的 UTF-8 逗号分隔 CSV，保留编码前导零。它无法直接读取 `.xlsx`、恢复已丢失的零或验证远程主数据。示例字段和规则需按实际业务核对。

## 在 AI 对话中使用技能

把对应的 `SKILL.md` 作为附件或文本交给 AI，并要求按文件排查。示例提问为“本月结不了账”。预期先询问模块和脱敏报错，再补齐范围和操作上下文。

Hermes 中已通过显式读取文件验证月末排查流程。自动技能发现及加载、ChatGPT、Codex、Claude Code 均未测试。未进行金蝶实机验证。

参见[变更记录](CHANGELOG.md)和[贡献说明](CONTRIBUTING.md)。