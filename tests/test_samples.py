"""표본이 실제로 그 현상을 만드는지 확인한다.

표본이 현상을 안 만들면 이 저장소는 아무것도 못 보인다. 그래서 표본 자체를 시험한다.
"""
import tempfile
import unittest
from pathlib import Path

from samples.make_samples import MAKERS, main as make_main
from src.compare import CHARS_DIFFER, ORDER_ONLY, SAME, compare
from src.read import control_chars, read_all


class 표본(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name)
        make_main(["--out", str(cls.out)])

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def 갈래(self, name):
        return compare(read_all(self.out / name))["갈래"]

    def test_네_건이_만들어진다(self):
        self.assertEqual(len(list(self.out.glob("*.pdf"))), len(MAKERS))

    def test_쪽번호를_먼저_그리면_순서가_갈린다(self):
        self.assertEqual(self.갈래("footer-first.pdf"), ORDER_ONLY)

    def test_두_단은_순서가_갈린다(self):
        self.assertEqual(self.갈래("two-column.pdf"), ORDER_ONLY)

    def test_제어문자는_한쪽에서_사라진다(self):
        row = compare(read_all(self.out / "control-char.pdf"))
        self.assertEqual(row["갈래"], CHARS_DIFFER)
        self.assertGreater(row["잃음"], 0)
        self.assertEqual(row["얻음"], 0, "얻는 쪽은 이 표본에서 나오면 안 된다")

    def test_대조군은_갈리지_않는다(self):
        self.assertEqual(self.갈래("plain.pdf"), SAME)

    def test_제어문자_표본에만_제어문자가_있다(self):
        with_ctrl = control_chars(read_all(self.out / "control-char.pdf")["기본"])
        without = control_chars(read_all(self.out / "plain.pdf")["기본"])
        self.assertGreater(with_ctrl, 0)
        self.assertEqual(without, 0)


if __name__ == "__main__":
    unittest.main()
