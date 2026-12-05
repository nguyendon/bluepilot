import unittest
from pathlib import Path
from unittest.mock import patch

from build_installer import build, download_base, replace_slot


class TestInstaller(unittest.TestCase):
    @patch("build_installer.subprocess.run")
    def test_requests_installer_for_modern_agnos(self, run) -> None:
        download_base(Path("base"))
        command = run.call_args.args[0]
        self.assertEqual(command[command.index("-A") + 1], "AGNOSSetup-19.9")
        self.assertEqual(
            command[command.index("-H") + 1], "X-openpilot-device-type: tizi"
        )
        self.assertTrue(run.call_args.kwargs["check"])

    def test_preserves_binary_layout(self) -> None:
        slot = b"old?          "
        data = b"\x01prefix\0" + slot + b"\0suffix\xff"
        result = replace_slot(data, slot, b"new-url")
        self.assertEqual(len(result), len(data))
        self.assertEqual(result, b"\x01prefix\0new-url?      \0suffix\xff")

    def test_rejects_overflow_and_delimiters(self) -> None:
        for new in (b"x" * 20, b"a?b", b"a\0b"):
            with self.subTest(new=new), self.assertRaises(ValueError):
                replace_slot(b"old?   \0", b"old?   ", new)

    def test_requires_one_complete_string(self) -> None:
        for data in (b"old?   x", b"old?   \0old?   \0", b"missing"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                replace_slot(data, b"old?   ", b"new")

    def test_rejects_unreviewed_base(self) -> None:
        with self.assertRaisesRegex(ValueError, "Installer changed"):
            build(b"unexpected executable")


if __name__ == "__main__":
    unittest.main()
