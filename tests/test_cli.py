import hashlib
import io
import os
from pathlib import Path
import stat
import subprocess
import unittest
from unittest import mock

from jp_corp_num_check import cli

ROOT = Path(__file__).resolve().parent.parent


class CliTests(unittest.TestCase):
    def assert_judge(self, data, code, output):
        self.assertEqual(cli.judge(data), (code, output))

    def process(self, *args, data=None, module="jp_corp_num_check"):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT,
                              input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_process(self, result, code, out, err=b""):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, out, err))

    def run_mocked(self, path="example"):
        output = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(cli.sys, "stdout", output):
            status = cli.main([path])
            output.flush()
            return status, output.buffer.getvalue()

    def test_printed_sums(self):
        self.assertEqual(cli.sums(b"700110005901"), (11, 13, 37))

    def test_printed_last_digit_bad_check(self):
        self.assertEqual(cli.sums(b"700110005902"), (12, 13, 38))
        self.assert_judge(b"8700110005902", 1, b"error bad-check\n")

    def test_swap_sums(self):
        self.assertEqual(cli.sums(b"700110005991"), (11, 22, 55))

    def test_printed_pass(self):
        self.assert_judge(b'8700110005901\n', 0, b'jp-corp 8700110005901\n')

    def test_printed_pass_without_lf(self):
        self.assert_judge(b'8700110005901', 0, b'jp-corp 8700110005901\n')

    def test_printed_wrong_first_bad_check(self):
        self.assert_judge(b'7700110005901\n', 1, b'error bad-check\n')

    def test_left_to_right_bad_check(self):
        self.assert_judge(b'1700110005901', 1, b'error bad-check\n')

    def test_swap_pass(self):
        self.assert_judge(b'8700110005991', 0, b'jp-corp 8700110005991\n')

    def test_swap_wrong_first_bad_check(self):
        self.assert_judge(b'7700110005991', 1, b'error bad-check\n')

    def test_remainder_zero_pass(self):
        self.assert_judge(b'9000000000000', 0, b'jp-corp 9000000000000\n')

    def test_remainder_zero_bad_check(self):
        self.assert_judge(b'0000000000000', 1, b'error bad-check\n')

    def test_remainder_zero_nonzero_pass(self):
        self.assert_judge(b'9000000000009', 0, b'jp-corp 9000000000009\n')

    def test_remainder_zero_nonzero_bad_check(self):
        self.assert_judge(b'0000000000009', 1, b'error bad-check\n')

    def test_even_nine_remainder_zero_pass(self):
        self.assert_judge(b'9000000000090', 0, b'jp-corp 9000000000090\n')

    def test_even_nine_remainder_zero_bad_check(self):
        self.assert_judge(b'0000000000090', 1, b'error bad-check\n')

    def test_all_nines_pass(self):
        self.assert_judge(b'9999999999999', 0, b'jp-corp 9999999999999\n')

    def test_all_nines_bad_check(self):
        self.assert_judge(b'8999999999999', 1, b'error bad-check\n')

    def test_empty_bad_length(self):
        self.assert_judge(b'', 1, b'error bad-length\n')

    def test_lone_lf_bad_length(self):
        self.assert_judge(b'\n', 1, b'error bad-length\n')

    def test_twelve_digits_bad_length(self):
        self.assert_judge(b'870011000590\n', 1, b'error bad-length\n')

    def test_fourteen_digits_bad_length(self):
        self.assert_judge(b'87001100059010\n', 1, b'error bad-length\n')

    def test_sixty_four_digits_bad_length(self):
        self.assert_judge(b'1111111111111111111111111111111111111111111111111111111111111111', 1, b'error bad-length\n')

    def test_sixty_four_digits_plus_lf_too_large(self):
        self.assert_judge(b'1111111111111111111111111111111111111111111111111111111111111111\n', 1, b'error too-large\n')

    def test_sixty_five_digits_too_large(self):
        self.assert_judge(b'11111111111111111111111111111111111111111111111111111111111111111', 1, b'error too-large\n')

    def test_sixty_five_letters_too_large(self):
        self.assert_judge(b'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT', 1, b'error too-large\n')

    def test_space_bad_char(self):
        self.assert_judge(b'8700 110005901\n', 1, b'error bad-char\n')

    def test_hyphen_bad_char(self):
        self.assert_judge(b'8700-11000590\n', 1, b'error bad-char\n')

    def test_leading_t_bad_char(self):
        self.assert_judge(b'T700110005901\n', 1, b'error bad-char\n')

    def test_invoice_prefix_bad_char(self):
        self.assert_judge(b'T8700110005901\n', 1, b'error bad-char\n')

    def test_letter_inside_bad_char(self):
        self.assert_judge(b'870011000590A\n', 1, b'error bad-char\n')

    def test_grouped_hyphen_bad_char(self):
        self.assert_judge(b'8-7001-1000590\n', 1, b'error bad-char\n')

    def test_second_lf_bad_char(self):
        self.assert_judge(b'8700110005901\n\n', 1, b'error bad-char\n')

    def test_crlf_bad_char(self):
        self.assert_judge(b'8700110005901\r\n', 1, b'error bad-char\n')

    def test_bare_cr_bad_char(self):
        self.assert_judge(b'8700110005901\r', 1, b'error bad-char\n')

    def test_short_with_space_bad_char(self):
        self.assert_judge(b'8700 110005\n', 1, b'error bad-char\n')

    def test_nul_bad_char(self):
        self.assert_judge(b'8700110005901\x00', 1, b'error bad-char\n')

    def test_digit_one_pass(self):
        self.assert_judge(b'1000000000008', 0, b'jp-corp 1000000000008\n')

    def test_digit_one_bad_check(self):
        self.assert_judge(b'2000000000008', 1, b'error bad-check\n')

    def test_digit_two_pass(self):
        self.assert_judge(b'2000000000007', 0, b'jp-corp 2000000000007\n')

    def test_digit_two_bad_check(self):
        self.assert_judge(b'1000000000007', 1, b'error bad-check\n')

    def test_digit_three_pass(self):
        self.assert_judge(b'3000000000006', 0, b'jp-corp 3000000000006\n')

    def test_digit_three_bad_check(self):
        self.assert_judge(b'4000000000006', 1, b'error bad-check\n')

    def test_digit_four_pass(self):
        self.assert_judge(b'4000000000005', 0, b'jp-corp 4000000000005\n')

    def test_digit_four_bad_check(self):
        self.assert_judge(b'5000000000005', 1, b'error bad-check\n')

    def test_digit_five_pass(self):
        self.assert_judge(b'5000000000004', 0, b'jp-corp 5000000000004\n')

    def test_digit_five_bad_check(self):
        self.assert_judge(b'6000000000004', 1, b'error bad-check\n')

    def test_digit_six_pass(self):
        self.assert_judge(b'6000000000003', 0, b'jp-corp 6000000000003\n')

    def test_digit_six_bad_check(self):
        self.assert_judge(b'7000000000003', 1, b'error bad-check\n')

    def test_digit_seven_pass(self):
        self.assert_judge(b'7000000000002', 0, b'jp-corp 7000000000002\n')

    def test_digit_seven_bad_check(self):
        self.assert_judge(b'8000000000002', 1, b'error bad-check\n')

    def test_digit_eight_pass(self):
        self.assert_judge(b'8000000000001', 0, b'jp-corp 8000000000001\n')

    def test_digit_eight_bad_check(self):
        self.assert_judge(b'9000000000001', 1, b'error bad-check\n')

    def test_fullwidth_digit_bad_char(self):
        self.assert_judge(("\uFF11" + "0" * 12).encode(), 1, b"error bad-char\n")

    def test_arabic_digit_bad_char(self):
        self.assert_judge(("\u0661" + "0" * 12).encode(), 1, b"error bad-char\n")

    def assert_usage(self, *args, module="jp_corp_num_check"):
        self.assert_process(self.process(*args, module=module), 2, b"", b"usage: jp-corp-num-check <file>\n")

    def test_no_args_usage(self):
        self.assert_usage()

    def test_two_paths_usage(self):
        with mock.patch.object(cli.os, "open", side_effect=AssertionError("opened")):
            with mock.patch.object(cli.sys, "stderr", io.StringIO()) as error:
                self.assertEqual(cli.main(["one", "two"]), 2)
                self.assertEqual(error.getvalue(), "usage: jp-corp-num-check <file>\n")
        self.assert_usage("one", "two")

    def test_unknown_flag_usage(self):
        self.assert_usage("--nope")

    def test_double_dash_usage(self):
        self.assert_usage("--")

    def test_short_unknown_usage(self):
        self.assert_usage("-n")

    def test_newline_in_flag_usage(self):
        self.assert_usage("-\n")

    def test_help_short(self):
        self.assert_process(self.process("-h"), 0, b"jp-corp-num-check <file>\nCheck one saved 13-digit Japanese corporate number.\n")

    def test_help_long(self):
        self.assert_process(self.process("--help"), 0, b"jp-corp-num-check <file>\nCheck one saved 13-digit Japanese corporate number.\n")

    def test_help_with_path_is_usage(self):
        self.assert_usage("-h", "samples/clean.txt")

    def test_dash_stdin_clean(self):
        self.assert_process(self.process("-", data=b"8700110005901\n"), 0, b"jp-corp 8700110005901\n")

    def test_module_main_usage(self):
        self.assert_usage(module="jp_corp_num_check")

    def test_module_cli_usage(self):
        self.assert_usage(module="jp_corp_num_check.cli")

    def test_clean_sample_stdout(self):
        result = self.process("samples/clean.txt")
        self.assert_process(result, 0, b"jp-corp 8700110005901\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "e4a0cb27f82e345e8b6ed9d18a5fdb18")

    def test_failing_sample_stdout(self):
        result = self.process("samples/failing.txt")
        self.assert_process(result, 1, b"error bad-check\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "de7b50bd37fe82697068743acd95f631")

    def test_missing_path_unreadable(self):
        self.assert_process(self.process("samples/missing.txt"), 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_process(self.process("tests"), 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_process(self.process(".git"), 1, b"error unreadable\n")

    def test_symlink_does_not_open(self):
        with mock.patch.object(cli.os, "lstat", return_value=mock.Mock(st_mode=stat.S_IFLNK)), mock.patch.object(cli.os, "open", side_effect=AssertionError("opened")):
            self.assertEqual(self.run_mocked(), (1, b"error symlink\n"))

    def test_open_oserror_unreadable(self):
        with mock.patch.object(cli.os, "lstat", return_value=mock.Mock(st_mode=stat.S_IFREG)), mock.patch.object(cli.os, "open", side_effect=PermissionError):
            self.assertEqual(self.run_mocked(), (1, b"error unreadable\n"))

    def test_read_oserror_unreadable(self):
        with mock.patch.object(cli.os, "lstat", return_value=mock.Mock(st_mode=stat.S_IFREG)), mock.patch.object(cli.os, "open", return_value=42), mock.patch.object(cli.os, "read", side_effect=IsADirectoryError), mock.patch.object(cli.os, "close") as close:
            self.assertEqual(self.run_mocked(), (1, b"error unreadable\n"))
            close.assert_called_once_with(42)

    def test_regular_gitdir_file_is_bad_char(self):
        with mock.patch.object(cli.os, "lstat", return_value=mock.Mock(st_mode=stat.S_IFREG)), mock.patch.object(cli.os, "open", return_value=42), mock.patch.object(cli.os, "read", return_value=b"gitdir: unused\n") as read, mock.patch.object(cli.os, "close") as close:
            self.assertEqual(self.run_mocked(), (1, b"error bad-char\n"))
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)

    def test_check_script_is_offline(self):
        check = ROOT / "check"
        self.assertTrue(check.stat().st_mode & stat.S_IXUSR)
        self.assertIn("python3 -B", check.read_text())
        self.assertNotIn("mktemp", check.read_text())

    def test_packaging_metadata(self):
        text = (ROOT / "pyproject.toml").read_text()
        for expected in ('name = "jp-corp-num-check"', 'version = "0.1.0"', 'build-backend = "setuptools.build_meta"', 'description = "Check one saved Japanese corporate number offline."', 'requires-python = ">=3.9"', 'license = "MIT"', 'jp-corp-num-check = "jp_corp_num_check.cli:main"', 'Homepage = "https://github.com/bde-labs/jp-corp-num-check"', 'Issues = "https://github.com/bde-labs/jp-corp-num-check/issues"', 'setuptools>=77', 'packages = ["jp_corp_num_check"]'):
            self.assertIn(expected, text)
