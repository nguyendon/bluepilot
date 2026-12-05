import unittest

from build_installer import build, replace_slot


class TestInstaller(unittest.TestCase):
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
