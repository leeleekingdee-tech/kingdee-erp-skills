# Kingdee ERP Skills

[简体中文](README.md)

An independent community project for Kingdee Cloud Galaxy ERP Enterprise implementation. It includes [month-end close triage](skills/kingdee-month-end-triage/SKILL.md) and [preflight checks for material import CSV files](skills/kingdee-csv-preflight/SKILL.md). All examples are fictional. There is no official endorsement from Kingdee.

Download and extract the project, then run these commands from its root. Use Python 3.9 or newer. No third-party dependencies are required.

```sh
python -X utf8 tools/check_csv.py examples/material-valid.csv --rules examples/material-rules.json
python -X utf8 tools/check_csv.py examples/material-invalid.csv --rules examples/material-rules.json
python -m unittest discover -s tests -v
```

The valid example prints `未发现异常` (no issues) and exits with code `0`. The invalid example exits with `1` and reports a missing name on line 2, plus whitespace and a duplicate code on line 3. File or rule errors return `2`. The tool reads comma-separated UTF-8 CSV, preserves leading zeros, and leaves input files untouched. Use a rules file that matches your actual import template. Direct `.xlsx` support and ERP integration are outside the current scope.

Attach or paste a `SKILL.md` into an AI conversation and ask the assistant to follow it. The month-end triage workflow was exercised by explicitly reading the file in Hermes. Automatic skill discovery, ChatGPT, Codex, Claude Code, and live ERP verification are pending.

See the [changelog](CHANGELOG.md) and [contribution guide](CONTRIBUTING.md).