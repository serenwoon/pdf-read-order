"""갈래 판정과 집계. PDF 없이 문자열만으로 돈다."""
import unittest

from src.compare import CHARS_DIFFER, ORDER_ONLY, SAME, compare, first_divergence, summarize


def two(left, right):
    return {"기본": left, "sort": right}


class 갈래(unittest.TestCase):
    def test_같은_문자열은_같음이다(self):
        row = compare(two("가나다", "가나다"))
        self.assertEqual(row["갈래"], SAME)
        self.assertEqual(row["잃음"], 0)
        self.assertEqual(row["얻음"], 0)

    def test_공백만_다르면_같음이다(self):
        # 공백은 읽기 방식에 따라 거의 항상 달라진다. 안 지우면 모든 문서가 「다름」이 된다.
        row = compare(two("가 나\n다", "가나다"))
        self.assertEqual(row["갈래"], SAME)

    def test_차례만_다르면_순서만이다(self):
        row = compare(two("왼쪽오른쪽", "오른쪽왼쪽"))
        self.assertEqual(row["갈래"], ORDER_ONLY)
        self.assertEqual(row["잃음"], 0)
        self.assertEqual(row["얻음"], 0)

    def test_한쪽이_흘리면_문자가_다름이다(self):
        row = compare(two("가\x01나\x01다", "가나다"))
        self.assertEqual(row["갈래"], CHARS_DIFFER)
        self.assertEqual(row["잃음"], 2)
        self.assertEqual(row["얻음"], 0)

    def test_잃음과_얻음을_합치지_않는다(self):
        # 합치면 방향이 지워진다. 흘린 것과 더 얻은 것은 다른 사고다.
        row = compare(two("가나", "가다"))
        self.assertEqual(row["잃음"], 1)
        self.assertEqual(row["얻음"], 1)
        self.assertEqual(row["갈래"], CHARS_DIFFER)

    def test_빈_문서는_같음이다(self):
        row = compare(two("", ""))
        self.assertEqual(row["갈래"], SAME)
        self.assertEqual(row["글자수"], 0)

    def test_두_방식이_아니면_거부한다(self):
        with self.assertRaises(ValueError):
            compare({"하나만": "가"})


class 첫불일치(unittest.TestCase):
    def test_앞에서부터_같은_길이를_센다(self):
        self.assertEqual(first_divergence("abcd", "abxd"), 2)

    def test_첫_글자부터_다르면_0이다(self):
        self.assertEqual(first_divergence("abc", "xbc"), 0)

    def test_같으면_길이를_돌려준다(self):
        self.assertEqual(first_divergence("abc", "abc"), 3)

    def test_앞부분_일치율이_붙는다(self):
        row = compare(two("가나다라", "가나마바"))
        self.assertEqual(row["첫 불일치"], 2)
        self.assertEqual(row["앞부분 일치율"], 50.0)


class 집계(unittest.TestCase):
    def test_갈래별로_센다(self):
        rows = [
            compare(two("가", "가")),
            compare(two("가나", "나가")),
            compare(two("가\x01", "가")),
        ]
        s = summarize(rows)
        self.assertEqual(s["문서"], 3)
        self.assertEqual(s["갈래"][SAME], 1)
        self.assertEqual(s["갈래"][ORDER_ONLY], 1)
        self.assertEqual(s["갈래"][CHARS_DIFFER], 1)

    def test_잃음은_문자가_다른_문서에서만_센다(self):
        rows = [compare(two("가나", "나가")), compare(two("가\x01나", "가나"))]
        s = summarize(rows)
        self.assertEqual(s["문자가 다른 문서"], 1)
        self.assertEqual(s["잃음 합"], 1)
        self.assertEqual(s["얻음 합"], 0)


if __name__ == "__main__":
    unittest.main()


class 반올림에_속지_않기(unittest.TestCase):
    """「첫 글자부터 다름」을 앞부분 일치율로 세면 한 건을 더 센다.

    2026-09-03 에 실제로 그랬다 -- 4,510 자 중 1 자가 맞은 문서의 일치율이
    소수 한 자리 반올림으로 0.0% 가 나와, 55 건을 56 건으로 발표했다.
    """

    def test_한_글자만_맞아도_첫_글자부터는_아니다(self):
        a = "가" + "나" * 4509
        b = "가" + "다" * 4509
        row = compare({"왼쪽": a, "오른쪽": b})
        self.assertEqual(row["첫 불일치"], 1)
        self.assertEqual(row["앞부분 일치율"], 0.0, "반올림으로 0.0 이 되는 것이 이 시험의 전제다")

    def test_요약은_반올림을_안_쓴다(self):
        one_char = compare({"왼쪽": "가" + "나" * 4509, "오른쪽": "가" + "다" * 4509})
        from_zero = compare({"왼쪽": "나" * 10, "오른쪽": "다" * 10})
        for r in (one_char, from_zero):
            r["갈래"] = ORDER_ONLY          # 갈래는 이 시험의 관심사가 아니다
        s = summarize([one_char, from_zero])
        self.assertEqual(s["첫 글자부터 다름"], 1, "한 글자라도 맞았으면 안 센다")
