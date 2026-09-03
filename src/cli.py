"""PDF 가 든 폴더를 받아 읽기 방식에 따라 텍스트가 얼마나 갈리는지 낸다.

    python -m src.cli <폴더> [--json 파일]

판정하지 않는다. 어느 읽기 방식이 옳은지도 정하지 않는다. 갈래별 건수와
문서별 표를 낼 뿐이다.
"""
import argparse
import io
import json
import sys
import unicodedata
from pathlib import Path

from .compare import CHARS_DIFFER, ORDER_ONLY, SAME, compare, summarize
from .read import ORDERS, read_all

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def width(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(s))


def pad(s, w):
    return " " * max(0, w - width(s)) + str(s)


def scan(folder):
    rows, failed = [], []
    for pdf in sorted(Path(folder).glob("*.pdf")):
        try:
            texts = read_all(pdf)
        except Exception as exc:                      # noqa: BLE001 - 어떤 이유든 못 읽은 것은 못 읽은 것이다
            failed.append((pdf.name, type(exc).__name__))
            continue
        row = compare(texts)
        row["파일"] = pdf.stem
        rows.append(row)
    return rows, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description="같은 PDF 를 읽기 방식만 바꿔 읽고 텍스트가 갈리는지 본다")
    ap.add_argument("folder", help="PDF 가 든 폴더")
    ap.add_argument("--json", dest="out", help="문서별 판정을 이 경로에 JSON 으로 쓴다")
    args = ap.parse_args(argv)

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"폴더가 없다: {folder}")
        return 2

    rows, failed = scan(folder)
    names = [n for n, _ in ORDERS]
    head = f"PDF {len(rows)}건 · 읽기 방식 {names[0]} 대 {names[1]}"
    if failed:
        head += f" · 못 읽음 {len(failed)}건 {[f for f, _ in failed]}"
    print(head)

    if not rows:
        print()
        print(f"잰 것이 없다. {folder} 에 pdf 가 없다.")
        return 1

    s = summarize(rows)
    print()
    print("갈래")
    for kind in (SAME, ORDER_ONLY, CHARS_DIFFER):
        n = s["갈래"].get(kind, 0)
        print(f"  {pad(kind, 12)} {n:5}  ({n / s['문서'] * 100:.1f}%)")
    print()
    print("  「순서만」은 문자를 세면 같고 늘어선 차례만 다르다 — 잃은 것은 없지만,")
    print("  줄이나 덩어리를 건너뛰는 부분문자열 찾기는 그 자리에서 깨진다.")
    print("  「문자가 다름」은 조용하다. 한쪽이 무언가를 흘렸는데 티가 안 난다.")
    print()

    if s["문자가 다른 문서"]:
        print(f"문자가 달라진 문서 {s['문자가 다른 문서']}건 — 잃음 {s['잃음 합']:,} · 얻음 {s['얻음 합']:,}")
        cols = ["파일", "글자수", "잃음", "얻음", f"제어문자({names[0]})"]
        print("  " + "".join(pad(c, 16) for c in cols))
        for r in sorted((r for r in rows if r["갈래"] == CHARS_DIFFER), key=lambda r: -(r["잃음"] + r["얻음"])):
            cells = [r["파일"], f"{r['글자수']:,}", f"{r['잃음']:,}", f"{r['얻음']:,}", f"{r['제어문자'][names[0]]:,}"]
            print("  " + "".join(pad(c, 16) for c in cells))
        print()

    order_rows = [r for r in rows if r["갈래"] == ORDER_ONLY]
    if order_rows:
        zero = sum(1 for r in order_rows if r["앞부분 일치율"] == 0.0)
        print(f"순서만 바뀐 문서 {len(order_rows)}건 중 첫 글자부터 다른 것 {zero}건")
        print()

    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"요약": s, "문서": rows, "못 읽음": failed}, f, ensure_ascii=False, indent=1)
        print(f"→ {args.out}")

    print("어느 읽기 방식이 옳은지 이 도구는 정하지 않는다. 갈리는지만 본다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
