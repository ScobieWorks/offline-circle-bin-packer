import unittest
import io
import json
import tempfile
import shutil
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch
import offline_circle_bin_packer

def orion_open_fixture_result(result_path):
    return open(result_path, 'w', encoding='utf-8', newline='')

class TestCirclePacker(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.input_path = self.tmp_dir / 'input.csv'
        self.json_path = self.tmp_dir / 'report.json'

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def write_csv(self, rows):
        with orion_open_fixture_result(self.input_path) as f:
            for row in rows:
                f.write(f'{row}\n')

    def capture_output(self, argv):
        f_out = io.StringIO()
        f_err = io.StringIO()
        with redirect_stdout(f_out), redirect_stderr(f_err):
            try:
                offline_circle_bin_packer.main(argv)
            except SystemExit as e:
                return (e.code, f_out.getvalue(), f_err.getvalue())
        return (0, f_out.getvalue(), f_err.getvalue())

    def test_successful_packing(self):
        self.write_csv(['1', '1', '1'])
        code, out, err = self.capture_output(['--width', '10', '--max-height', '10', '--input', str(self.input_path)])
        self.assertEqual(code, 0)
        self.assertIn('Success: True', out)
        self.assertIn('Total height used: 2.000000', out)
        circles = []
        for line in out.splitlines():
            if line.startswith('  x='):
                parts = line.strip().split()
                x = float(parts[0].split('=')[1])
                y = float(parts[1].split('=')[1])
                r = float(parts[2].split('=')[1])
                circles.append((x, y, r))
        self.assertEqual(circles, [(1.0, 1.0, 1.0), (3.0, 1.0, 1.0), (5.0, 1.0, 1.0)])

    def test_infeasible_packing(self):
        self.write_csv(['2', '2', '2'])
        code, out, err = self.capture_output(['--width', '5', '--max-height', '3', '--input', str(self.input_path)])
        self.assertEqual(code, 0)
        self.assertIn('Success: False', out)
        self.assertIn('Total height used: 0.000000', out)

    def test_json_output(self):
        self.write_csv(['1', '1'])
        code, out, err = self.capture_output(['--width', '10', '--max-height', '10', '--input', str(self.input_path), '--json-output', str(self.json_path)])
        self.assertEqual(code, 0)
        self.assertTrue(self.json_path.exists())
        with self.json_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertTrue(data['success'])
        self.assertAlmostEqual(data['total_height'], 2.0)
        self.assertEqual(len(data['circles']), 2)
        self.assertEqual(data['circles'][0], {'x': 1.0, 'y': 1.0, 'r': 1.0})

    def test_invalid_rows(self):
        self.write_csv(['1', '', 'abc', '2'])
        code, out, err = self.capture_output(['--width', '10', '--max-height', '10', '--input', str(self.input_path)])
        self.assertEqual(code, 0)
        self.assertIn('Success: True', out)
        circles = []
        for line in out.splitlines():
            if line.startswith('  x='):
                parts = line.strip().split()
                x = float(parts[0].split('=')[1])
                y = float(parts[1].split('=')[1])
                r = float(parts[2].split('=')[1])
                circles.append((x, y, r))
        self.assertEqual(len(circles), 2)
if __name__ == '__main__':
    unittest.main()
