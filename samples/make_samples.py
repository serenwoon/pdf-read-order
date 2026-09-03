"""세 현상을 일부러 만든 PDF 를 찍는다. 실물 문서는 이 저장소에 없다.

    python samples/make_samples.py --out samples/generated

만드는 것 넷.

    footer-first.pdf  쪽번호를 본문보다 먼저 그린 쪽. 실물에서 가장 흔한 모양이고,
                      읽기 방식에 따라 쪽번호가 맨 앞으로 왔다 맨 뒤로 갔다 한다.
    two-column.pdf    오른쪽 단을 왼쪽 단보다 먼저 그린 쪽. 눈으로 읽는 순서와
                      문서에 적힌 순서가 어긋난다.
    control-char.pdf  글자 사이에 U+0001 이 든 쪽. 한글 워드프로세서로 내보낸
                      문서에서 실제로 본 모양이고, 읽기 방식에 따라 조용히 사라진다.
    plain.pdf         한 단짜리 평범한 쪽. 갈리지 않는 대조군이다.

🔴 **표본 문장은 라틴 문자다.** 한글 글꼴은 기기마다 있고 없고가 달라서, 표본이
글꼴에 기대면 남의 기기에서 재현이 안 된다. 재는 현상(덩어리 순서·문자 유실)은
언어와 무관하다. 실물 한국어 문서에서 잰 값은 README 에 있다.

지어낸 문장만 쓴다. 기관 이름도 사업 이름도 없다.
"""
import argparse
import sys
from pathlib import Path

import fitz

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

BODY = [
    "Notice of recruitment for the 2026 intake.",
    "Applications close on 30 September.",
    "Certificates must be valid on the closing date.",
]


def footer_first(path):
    """쪽번호를 본문보다 먼저 그린다 — 실물에서 본 그 모양이다."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((283, 788), "- 1 -", fontsize=9)
    for i, line in enumerate(BODY):
        page.insert_text((57, 70 + i * 26), line, fontsize=11)
    doc.save(path)
    doc.close()


def two_column(path):
    """오른쪽 단을 먼저 그린다."""
    doc = fitz.open()
    page = doc.new_page()
    for i in range(4):
        page.insert_text((320, 100 + i * 24), f"Right column line {i + 1}.", fontsize=11)
    for i in range(4):
        page.insert_text((60, 100 + i * 24), f"Left column line {i + 1}.", fontsize=11)
    doc.save(path)
    doc.close()


def control_char(path):
    """공백 자리에 U+0001 을 넣는다. 눈에는 안 보이고 텍스트에는 남는다."""
    doc = fitz.open()
    page = doc.new_page()
    for i, line in enumerate(BODY):
        page.insert_text((60, 100 + i * 24), line.replace(" ", ""), fontsize=11)
    doc.save(path)
    doc.close()


def plain(path):
    doc = fitz.open()
    page = doc.new_page()
    for i, line in enumerate(BODY):
        page.insert_text((60, 100 + i * 24), line, fontsize=11)
    doc.save(path)
    doc.close()


MAKERS = (
    ("footer-first.pdf", footer_first),
    ("two-column.pdf", two_column),
    ("control-char.pdf", control_char),
    ("plain.pdf", plain),
)


def main(argv=None):
    ap = argparse.ArgumentParser(description="표본 PDF 를 만든다")
    ap.add_argument("--out", default="samples/generated")
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, make in MAKERS:
        make(out / name)

    made = sorted(p.name for p in out.glob("*.pdf"))
    print(f"{out} 에 {len(made)}건: {', '.join(made)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
