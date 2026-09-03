"""PDF 한 건을 여러 읽기 방식으로 읽는다. 어느 쪽이 맞는지 정하지 않는다.

PyMuPDF 의 get_text 는 쪽 안의 덩어리를 어떤 순서로 이어붙일지 고를 수 있다.
기본은 문서에 적힌 순서고, sort=True 는 위치로 다시 세운다. 둘 다 같은 PDF 를
읽는데 나오는 문자열이 다르다 -- 이 저장소가 재는 것이 그 차이다.

여기서 방식을 하나로 고정하지 않는 이유는, 고르는 순간 그 선택이 뒤의 모든
수치에 조용히 들어가기 때문이다. 고르지 않고 나란히 낸다.
"""
import re

import fitz  # PyMuPDF

# 읽는 방식. 이름은 결과 표의 열이 된다.
# 늘릴 수는 있지만, 늘리면 「어느 것이 맞나」를 묻고 싶어진다 -- 이 저장소는 그 물음에 답하지 않는다.
ORDERS = (
    ("기본", dict(sort=False)),
    ("sort", dict(sort=True)),
)

# 비교 전에 지우는 것. 공백만 지운다.
# 태그·제어문자까지 지우면 「문자가 줄었다」가 그 자리에서 사라져 버린다 -- 그게 이 저장소가
# 보려는 것이라 여기서는 안 지운다.
_WS = re.compile(r"\s+")


def strip_ws(text):
    return _WS.sub("", text or "")


def read_all(pdf_path):
    """방식마다 전문을 읽어 dict 로 돌려준다. 못 열면 예외를 그대로 올린다."""
    out = {}
    doc = fitz.open(pdf_path)
    try:
        for name, kwargs in ORDERS:
            out[name] = "".join(page.get_text(**kwargs) for page in doc)
    finally:
        doc.close()
    return out


def control_chars(text):
    """줄바꿈·탭을 뺀 제어문자 수. 한글 워드프로세서에서 내보낸 PDF 에 자주 있다."""
    return sum(1 for c in text or "" if ord(c) < 0x20 and c not in "\n\r\t")
