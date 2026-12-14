import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CheckCsvTests(unittest.TestCase):
    def check(self, contents):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'materials.csv'
            source.write_bytes(contents.encode('utf-8-sig'))
            result = subprocess.run(
                [sys.executable, '-X', 'utf8', str(ROOT / 'tools' / 'check_csv.py'),
                 str(source), '--rules', str(ROOT / 'examples' / 'material-rules.json')],
                capture_output=True, encoding='utf-8', check=False,
            )
            self.assertEqual(source.read_bytes(), contents.encode('utf-8-sig'))
            return result

    def test_leading_zeros_are_significant(self):
        result = self.check('code,name,unit\n001,螺丝,件\n1,螺母,件\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('未发现异常', result.stdout)

    def test_reports_required_whitespace_and_duplicate_with_line_numbers(self):
        result = self.check('code,name,unit\n001,,件\n 001 ,螺母,件\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('2\tname\t必填值为空', result.stdout)
        self.assertIn('3\tcode\t存在首尾空白', result.stdout)
        self.assertIn('3\tcode\t编码重复（首次出现在第 2 行）', result.stdout)

    def test_missing_header(self):
        result = self.check('name,unit\n螺母,件\n')
        self.assertEqual(result.returncode, 2)
        self.assertIn('第 1 行缺少表头：code', result.stderr)

    def test_multiline_record_reports_starting_line(self):
        result = self.check('code,name,unit\n001,"螺\n丝",件\n,螺母,件\n')
        self.assertEqual(result.returncode, 1)
        self.assertIn('4\tcode\t必填值为空', result.stdout)

    def test_malformed_row_is_an_input_error(self):
        result = self.check('code,name,unit\n001,螺丝\n')
        self.assertEqual(result.returncode, 2)
        self.assertIn('第 2 行的列数与表头不一致', result.stderr)
