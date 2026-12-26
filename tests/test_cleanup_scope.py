"""The cleanup entry point must stay read-only. All Windows filesystem calls are mocked."""

from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
import io
from pathlib import Path, PureWindowsPath
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


SKILL = Path(__file__).resolve().parents[1] / "skills" / "Geek-skills-c-drive-cleaner"
SPEC = spec_from_file_location("clean_temp", SKILL / "scripts" / "clean_temp.py")
clean_temp = module_from_spec(SPEC)
SPEC.loader.exec_module(clean_temp)
LOCAL = PureWindowsPath(r"C:\Users\Tester\AppData\Local")


def metadata(mode=stat.S_IFREG, size=1, attributes=0):
    return SimpleNamespace(st_mode=mode, st_size=size, st_file_attributes=attributes)


class CleanupScopeTests(unittest.TestCase):
    def setUp(self):
        self.os = self.enter_patch(patch.object(clean_temp, "os"))
        self.local = self.enter_patch(patch.object(clean_temp, "local_app_data", return_value=LOCAL))
        self.enter_patch(patch.object(clean_temp.sys, "platform", "win32"))
        self.enter_patch(patch("shutil.rmtree", side_effect=AssertionError("recursive deletion")))
        self.os.lstat.return_value = metadata(stat.S_IFDIR)
        self.out = io.StringIO()
        self.enter_patch(redirect_stderr(self.out))
        self.enter_patch(redirect_stdout(self.out))

    def enter_patch(self, context):
        value = context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        return value

    def tearDown(self):
        for name in ("remove", "unlink", "rmdir", "walk", "system"):
            getattr(self.os, name).assert_not_called()

    def test_old_execute_and_unknown_options_fail_before_scan(self):
        for args in (["--execute"], ["--execute", "YES"], ["--path", "D:\\"]):
            self.assertEqual(clean_temp.main(args), 2)
        self.local.assert_not_called()
        self.os.scandir.assert_not_called()

    def test_unsupported_os_fails_before_scan(self):
        with patch.object(clean_temp.sys, "platform", "linux"):
            self.assertEqual(clean_temp.main([]), 2)
        self.local.assert_not_called()
        self.os.scandir.assert_not_called()

    def test_other_drive_relative_and_traversal_are_rejected(self):
        for path in (r"D:\Local", r"C:Local", r"C:\Users\..\Local", r"\\server\share\Local"):
            self.local.return_value = PureWindowsPath(path)
            self.assertEqual(clean_temp.main([]), 1)
        self.os.scandir.assert_not_called()

    def test_reparse_point_in_parent_rejects_entire_preview(self):
        self.os.lstat.side_effect = [
            metadata(stat.S_IFDIR), metadata(stat.S_IFDIR, attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
        ]
        self.assertEqual(clean_temp.main([]), 1)
        self.os.scandir.assert_not_called()

    def test_inaccessible_directory_does_not_report_zero(self):
        self.os.scandir.side_effect = PermissionError("denied")
        self.assertEqual(clean_temp.main([]), 1)
        self.assertNotIn("合计", self.out.getvalue())

    def test_only_regular_top_level_files_contribute(self):
        entries = [Mock() for _ in range(4)]
        entries[0].stat.return_value = metadata(size=123)
        entries[1].stat.return_value = metadata(stat.S_IFDIR)
        entries[2].stat.return_value = metadata(attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
        entries[3].stat.side_effect = PermissionError("denied")
        self.os.scandir.return_value.__enter__.return_value = iter(entries)
        self.assertEqual(clean_temp.main([]), 0)
        self.os.scandir.assert_called_once_with(LOCAL / "Temp")
        for entry in entries:
            entry.stat.assert_called_once_with(follow_symlinks=False)
        self.assertIn("123 字节", self.out.getvalue())
        self.assertIn("跳过 3 项", self.out.getvalue())
        self.assertIn("未删除文件", self.out.getvalue())


if __name__ == "__main__":
    unittest.main()
