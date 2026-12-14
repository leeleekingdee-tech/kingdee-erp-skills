import argparse
import csv
import json
import sys
from pathlib import Path

RULES = ('required', 'unique', 'trim_check')


def load_rules(path):
    with path.open(encoding='utf-8-sig') as source:
        rules = json.load(source)
    if not isinstance(rules, dict) or rules.keys() - set(RULES):
        raise ValueError('规则应为 JSON 对象，支持 required、unique、trim_check')
    for name in RULES:
        fields = rules.setdefault(name, [])
        if not isinstance(fields, list) or any(
            not isinstance(field, str) or not field.strip() for field in fields
        ):
            raise ValueError(f'规则 {name} 应为非空字段名组成的数组')
        if len(fields) != len(set(fields)):
            raise ValueError(f'规则 {name} 中有重复字段名')
    if not any(rules.values()):
        raise ValueError('请至少配置一个检查字段')
    return rules


def check_csv(path, rules):
    issues = []
    seen = {field: {} for field in rules['unique']}
    with path.open(encoding='utf-8-sig', newline='') as source:
        rows = csv.reader(source, strict=True)
        header = next(rows, [])
        if not header or any(not field.strip() for field in header):
            raise ValueError('第 1 行的表头为空或包含空列名')
        if len(header) != len(set(header)):
            raise ValueError('第 1 行有重复表头')
        missing = sorted({field for fields in rules.values() for field in fields} - set(header))
        if missing:
            raise ValueError(f'第 1 行缺少表头：{", ".join(missing)}')
        while True:
            line = rows.line_num + 1
            row = next(rows, None)
            if row is None:
                break
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f'第 {line} 行的列数与表头不一致')
            values = dict(zip(header, row))
            for field in rules['required']:
                if not values[field].strip():
                    issues.append((line, field, '必填值为空', '补齐该字段'))
            for field in rules['trim_check']:
                if values[field] != values[field].strip():
                    issues.append((line, field, '存在首尾空白', '核对并移除首尾空白'))
            for field, first_lines in seen.items():
                key = values[field].strip()
                if not key:
                    continue
                first = first_lines.setdefault(key, line)
                if first != line:
                    reason = '编码重复' if field == 'code' else '值重复'
                    issues.append((line, field, f'{reason}（首次出现在第 {first} 行）',
                                   '核对两行并修正重复值'))
    return issues


def main():
    parser = argparse.ArgumentParser(description='离线检查 UTF-8 CSV 导入数据')
    parser.add_argument('csv_file', type=Path)
    parser.add_argument('--rules', required=True, type=Path)
    args = parser.parse_args()
    try:
        issues = check_csv(args.csv_file, load_rules(args.rules))
    except (OSError, ValueError, csv.Error) as error:
        print(f'输入错误：{error}', file=sys.stderr)
        return 2
    if not issues:
        print('未发现异常')
        return 0
    print('原始行号\t字段\t异常原因\t建议')
    for issue in issues:
        print(*issue, sep='\t')
    return 1


if __name__ == '__main__':
    sys.exit(main())
