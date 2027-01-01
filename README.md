# pdf-read-order

같은 PDF를 읽는 순서만 바꿔 두 번 읽고, 나온 글이 같은지 비교하는 도구입니다.

**공공기관 채용공고 104건에 돌려 보니 열에 아홉이 달라졌습니다.**

| 결과 | 건수 | 비율 |
|---|---:|---:|
| 글자는 같고 순서만 바뀜 | 94 | 90.4% |
| 글자가 다름 | 5 | 4.8% |
| 같음 | 5 | 4.8% |

PyMuPDF의 `get_text()`를 기본 순서와 `sort=True`로 돌리고, 공백을 지운 뒤 비교한 값입니다.

## 왜 문제인가

PDF에서 글을 꺼낼 때는 글 덩어리를 어떤 순서로 이을지 정해야 합니다. 이 선택은 대개 기본값으로 정해지고, 뒤에 나오는 모든 수치에 영향을 줍니다.

- **순서가 바뀌면** 두 덩어리에 걸친 구절을 한쪽 순서에서만 찾을 수 있습니다.
- **글자가 사라지면** 아무 신호도 나오지 않아 더 위험합니다. 글자가 달라진 5건은 모두 2,624자를 잃기만 했고, 그 수는 공백 자리에 들어 있던 제어문자의 수와 같았습니다.

## 돌려 보기

파이썬 3.9 이상과 PyMuPDF가 필요합니다. 3.12에서 확인했습니다.

```bash
pip install pymupdf
python samples/make_samples.py --out samples/generated   # 표본 네 건을 만듭니다
python -m src.cli samples/generated                      # 표본에 돌립니다
python -m src.cli <내 PDF 폴더> --json out.json           # 내 문서에 돌립니다
python -m unittest discover -s tests                     # 시험 30개
```

맥에서는 `python`을 `python3`으로 바꿉니다. 네트워크는 쓰지 않습니다.

## 한계

- 어느 순서가 옳은지는 정하지 않습니다. 사람이 읽은 정답이 없습니다.
- 읽는 방법 두 가지만 비교했습니다.
- 원본 PDF는 다시 배포하지 않습니다. [hiring-traps](https://github.com/serenwoon/hiring-traps)의 목록으로 같은 파일을 받을 수 있습니다.

## 정정

처음에는 121건이라고 발표했지만 글이 같은 사본 17건이 섞여 있어 2026년 9월 3일에 104건으로 고쳤습니다. 비율은 90.9%에서 90.4%로 거의 같습니다. 다른 정정은 [DETAILS.md](DETAILS.md#2026-09-03-정정)에 있습니다.

## 더 읽기

- [DETAILS.md](DETAILS.md): 글자가 사라진 문서 다섯 건, 표본을 만든 방법, 이 결과가 틀렸다고 볼 조건
- [pdf-space-guess](https://github.com/serenwoon/pdf-space-guess): PDF에서 빠지는 공백을 측정한 기록

[MIT 라이선스](LICENSE)입니다.
