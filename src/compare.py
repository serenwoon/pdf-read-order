"""두 읽기 방식의 결과를 견주어 문서 하나를 한 갈래로 넣는다. 점수를 내지 않는다.

갈래는 셋이다.

    같음        두 방식이 같은 문자열을 낸다
    순서만      문자를 세면 똑같은데 늘어선 차례가 다르다
    문자가 다름 한쪽에만 있는 문자가 있다 -- 즉 한쪽이 무언가를 흘렸거나 더 얻었다

세 번째가 위험한 이유는 조용해서다. 순서가 바뀌는 것은 이어붙인 문자열에서
부분문자열을 찾을 때 바로 티가 나지만, 문자가 사라지는 것은 티가 안 난다.
그래서 잃은 것과 얻은 것을 따로 센다 -- 합치면 방향이 지워진다.
"""
from collections import Counter

from .read import control_chars, strip_ws

SAME = "같음"
ORDER_ONLY = "순서만"
CHARS_DIFFER = "문자가 다름"


def first_divergence(a, b):
    """앞에서부터 몇 글자가 같은지. 두 문자열이 같으면 길이를 그대로 돌려준다."""
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def compare(texts):
    """읽기 방식별 전문 dict 를 받아 한 문서의 판정을 낸다.

    비교는 공백을 지운 뒤에 한다. 공백은 방식에 따라 거의 항상 달라서,
    안 지우면 모든 문서가 「다름」으로 나와 갈래가 아무 말도 못 한다.
    """
    names = list(texts)
    if len(names) != 2:
        raise ValueError(f"두 방식을 견준다. 받은 것: {names}")
    left, right = names
    a, b = strip_ws(texts[left]), strip_ws(texts[right])

    row = {
        "왼쪽": left,
        "오른쪽": right,
        "글자수": len(a),
        "제어문자": {n: control_chars(texts[n]) for n in names},
    }

    if not a and not b:
        row["갈래"] = SAME
        row["첫 불일치"] = None
        row["잃음"] = row["얻음"] = 0
        return row

    if a == b:
        row["갈래"] = SAME
        row["첫 불일치"] = None
        row["잃음"] = row["얻음"] = 0
        return row

    ca, cb = Counter(a), Counter(b)
    lost = sum((ca - cb).values())   # 왼쪽에만 있던 것 = 오른쪽이 흘린 것
    gained = sum((cb - ca).values())
    row["잃음"] = lost
    row["얻음"] = gained
    row["갈래"] = ORDER_ONLY if (lost == 0 and gained == 0) else CHARS_DIFFER

    kept = first_divergence(a, b)
    row["첫 불일치"] = kept
    # 앞에서부터 몇 %가 살아남았나. 0 이면 첫 글자부터 다르다.
    row["앞부분 일치율"] = round(kept / len(a) * 100, 1) if a else 0.0
    return row


def summarize(rows):
    """문서별 판정을 모아 갈래별 건수와, 문자가 달라진 문서의 잃음·얻음 합을 낸다.

    「첫 글자부터 다름」은 첫 불일치가 0 인 것만 센다. 앞부분 일치율로 세면
    안 된다 -- 그 값은 소수 한 자리로 반올림해서, 4,510 자 중 1 자가 맞은
    문서가 0.0% 로 나온다. 2026-09-03 에 그렇게 한 건을 더 세고 있었다.
    """
    kinds = Counter(r["갈래"] for r in rows)
    differ = [r for r in rows if r["갈래"] == CHARS_DIFFER]
    order_only = [r for r in rows if r["갈래"] == ORDER_ONLY]
    return {
        "문서": len(rows),
        "갈래": dict(kinds),
        "문자가 다른 문서": len(differ),
        "잃음 합": sum(r["잃음"] for r in differ),
        "얻음 합": sum(r["얻음"] for r in differ),
        "첫 글자부터 다름": sum(1 for r in order_only if r["첫 불일치"] == 0),
    }
