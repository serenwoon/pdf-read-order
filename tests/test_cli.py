"""CLI 가 끝까지 돌고, 빈 폴더에서 아무 말도 지어내지 않는지 본다."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from samples.make_samples import main as make_main
from src.cli import dedupe, main


def run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(argv)
    return code, buf.getvalue()


class 빈손(unittest.TestCase):
    def test_폴더가_없으면_2를_돌려준다(self):
        code, out = run(["없는폴더_" + "x" * 8])
        self.assertEqual(code, 2)
        self.assertIn("폴더가 없다", out)

    def test_pdf가_없으면_갈래표를_안_찍고_1을_돌려준다(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run([d])
        self.assertEqual(code, 1)
        self.assertIn("잰 것이 없다", out)
        self.assertNotIn("갈래", out)      # 0으로 찬 표를 찍지 않는다


class 표본에_돌린다(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name)
        make_main(["--out", str(cls.out)])

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_완주하고_0을_돌려준다(self):
        code, out = run([str(self.out)])
        self.assertEqual(code, 0)
        self.assertIn("PDF 4건", out)

    def test_세_갈래가_다_나온다(self):
        _, out = run([str(self.out)])
        for kind in ("같음", "순서만", "문자가 다름"):
            self.assertIn(kind, out)

    def test_어느_쪽이_옳은지_말하지_않는다(self):
        _, out = run([str(self.out)])
        self.assertIn("이 도구는 정하지 않는다", out)

    def test_json으로_쓰면_문서별_판정이_들어간다(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "out.json"
            code, _ = run([str(self.out), "--json", str(path)])
            self.assertEqual(code, 0)
            with io.open(path, encoding="utf-8") as f:
                data = json.load(f)
        self.assertEqual(data["요약"]["문서"], 4)
        self.assertEqual(len(data["문서"]), 4)
        self.assertIn("갈래", data["문서"][0])


if __name__ == "__main__":
    unittest.main()


class 사본_접기(unittest.TestCase):
    """텍스트가 같은 파일을 한 건으로 접는다.

    이 저장소가 처음 발표한 「121 건」은 이 접기를 안 한 값이었다. 실제
    고유 문서는 104 건이고, 접힌 17 건은 캐시를 피하려고 만든 재저장본과
    같은 공고가 두 번 올라온 것이었다.
    """

    def test_같은_키는_한_건으로_접는다(self):
        rows = [{"파일": "a", "텍스트키": "K1"},
                {"파일": "b", "텍스트키": "K1"},
                {"파일": "c", "텍스트키": "K2"}]
        kept, groups = dedupe(rows)
        self.assertEqual([r["파일"] for r in kept], ["a", "c"])
        self.assertEqual(groups, {"a": ["b"]})

    def test_접을_것이_없으면_묶음도_없다(self):
        rows = [{"파일": "a", "텍스트키": "K1"}, {"파일": "b", "텍스트키": "K2"}]
        kept, groups = dedupe(rows)
        self.assertEqual(len(kept), 2)
        self.assertEqual(groups, {})

    def test_먼저_나온_파일이_대표가_된다(self):
        rows = [{"파일": "z", "텍스트키": "K"}, {"파일": "a", "텍스트키": "K"}]
        kept, groups = dedupe(rows)
        self.assertEqual(kept[0]["파일"], "z")
        self.assertEqual(groups["z"], ["a"])
