"""보고서 표의 숫자를 이 폴더의 자료만으로 다시 계산한다. 소리와 모델은 필요 없다.

사용법: python score.py        (numpy만 있으면 된다. 1~2분 걸린다)

results 폴더의 npz에는 모델이 시험 소리마다 낸 36개 키의 확률(prob)과 정답(y)이 들어 있다.
- 키 하나: 확률이 가장 높은 키가 정답인 비율
- 비밀번호 10번 안: 여덟 키의 확률을 곱해 8자 후보에 순위를 매겼을 때 정답이 10번째 안인 비율
    D·E단계는 실제로 이어서 친 비밀번호 120번, A~C단계는 키 하나씩의 결과를 이어 붙인 3,000번의 추정이다.
"""
import csv
import heapq
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
KEYS = "0123456789abcdefghijklmnopqrstuvwxyz"


def rank(logp, truth, limit=10):
    """확률이 높은 순서로 후보를 하나씩 만들며 정답이 몇 번째인지 찾는다. limit을 넘으면 limit + 1."""
    order = np.argsort(-logp, axis=1)
    s = np.take_along_axis(logp, order, 1)
    target = tuple(int(np.flatnonzero(order[i] == t)[0]) for i, t in enumerate(truth))
    start = (0,) * len(truth)
    heap, seen = [(-s[:, 0].sum(), start)], {start}
    for r in range(1, limit + 1):
        v, c = heapq.heappop(heap)
        if c == target:
            return r
        for i in range(len(c)):
            if c[i] + 1 < s.shape[1]:
                n = c[:i] + (c[i] + 1,) + c[i + 1:]
                if n not in seen:
                    seen.add(n)
                    heapq.heappush(heap, (v + s[i, c[i]] - s[i, c[i] + 1], n))
    return limit + 1


def load(name):
    d = np.load(RES / f"{name}.npz")
    return d["prob"], d["y"]


def runs(name):
    """이름 뒤에 _seed0, _seed1, _seed2가 붙은 파일을 모두 읽는다."""
    return [load(str(p.relative_to(RES).with_suffix("")).replace("\\", "/")) for p in sorted(RES.glob(f"{name}_seed?.npz"))]


def top1(P, y):
    return float((P.argmax(1) == y).mean())


def combined(P, y, n=3000):
    """키 하나씩의 결과를 이어 붙인 8자 비밀번호 n개 (A~C단계)."""
    logp, by, rng, hit = np.log(P + 1e-9), [np.flatnonzero(y == k) for k in range(36)], np.random.default_rng(0), 0
    for _ in range(n):
        pw = rng.integers(0, 36, 8)
        hit += rank(logp[[rng.choice(by[k]) for k in pw]], pw) <= 10
    return hit / n


ITEMS = [e for e in map(json.loads, (HERE / "key_logs/E_pw/events.jsonl").read_text(encoding="utf-8").splitlines())
         if e["type"] == "item"]


def typed(P, y):
    """실제로 친 비밀번호 120번마다 10번 안에 맞혔는지 (D·E단계)."""
    logp = np.log(P + 1e-9)
    truth = [[KEYS.index(c) for c in e["text"]] for e in ITEMS]
    assert (np.concatenate(truth) == y).all()
    return np.array([rank(logp[8 * i:8 * i + 8], t) <= 10 for i, t in enumerate(truth)])


def interval(hits):
    """비밀번호 40개를 무작위로 1만 번 다시 뽑은 95% 구간."""
    item = np.array([e["item"] for e in ITEMS])
    per = np.array([np.mean(hits, 0)[item == u].mean() for u in sorted(set(item))])
    rng = np.random.default_rng(0)
    b = np.array([np.bincount(rng.integers(0, 40, 40), minlength=40) @ per for _ in range(10000)]) / 40
    return np.quantile(b, [.025, .975])


def show_combined(label, name, keep=None):
    R = [(P, y) if keep is None else (P[keep], y[keep]) for P, y in runs(name)]
    print(f"  {label:<34} 키 {np.mean([top1(*r) for r in R]):6.1%}   비밀번호 {np.mean([combined(*r) for r in R]):6.1%}   ({len(R)}번 학습)")


def show_typed(label, name):
    R = runs(name)
    h = [typed(*r) for r in R]
    lo, hi = interval(h)
    each = ", ".join(f"{x.mean():.1%}" for x in h)
    print(f"  {label:<34} 키 {np.mean([top1(*r) for r in R]):6.1%}   비밀번호 {np.mean(h):6.1%}   95% 구간 {lo:.1%}~{hi:.1%}   ({each})")


def main():
    print("A. 조용한 방에서 하나씩")
    for l, n in (("같은 녹음 A1", "A/A1"), ("같은 녹음 A2", "A/A2"), ("A1 → A2", "A/A1_to_A2"), ("A2 → A1", "A/A2_to_A1")):
        show_combined(l, n)
    for l, n in (("누르기 직전 배경음만, A1", "A/A1_background"), ("누르기 직전 배경음만, A2", "A/A2_background"), ("정답을 뒤섞음", "A/A1_shuffled")):
        print(f"  {l:<34} 키 {np.mean([top1(*r) for r in runs(n)]):6.1%}")

    print("B. 방송용 처리 (말소리 없음)")
    for l, c in (("압축만", "codec"), ("Speex", "speex"), ("게이트만", "gate"), ("RNNoise", "rnnoise"), ("RNNoise + 압축", "rnnoise_codec")):
        show_combined(f"{l}, 같은 녹음 A2", f"B/same_{c}_A2")
        show_combined(f"{l}, A1 → A2", f"B/own_{c}_A1_to_A2")
        show_combined(f"{l}, A2 → A1", f"B/own_{c}_A2_to_A1")
    for a, b in (("A1", "A2"), ("A2", "A1")):
        print(f"  원본으로 배우고 RNNoise 소리로 시험, {a} → {b}   키 {np.mean([top1(*r) for r in runs(f'B/raw_rnnoise_{a}_to_{b}')]):6.1%}")

    print("C. 말하면서 침 (모두 압축을 거침)")
    talk = np.array([r["talking"] == "1" for r in csv.DictReader(open(HERE / "C2_talking.csv", encoding="utf-8"))])
    for l, c in (("필터 없음", "codec"), ("RNNoise", "rnnoise_codec"), ("게이트 다음 RNNoise", "gate_rnnoise_codec"),
                 ("RNNoise 다음 게이트", "rnnoise_gate_codec"), ("RNNoise 다음 게이트, 6dB 크게", "rnnoise_gate_codec_g6")):
        show_combined(f"{l}, 말하는 중", f"C/same_{c}_C2", talk)
        show_combined(f"{l}, 멈춘 중", f"C/same_{c}_C2", ~talk)
    for a in ("A1", "A2"):
        show_combined(f"필터 없음, {a}로 배움, 말하는 중", f"C/own_codec_{a}_to_C2", talk)
        show_combined(f"필터 없음, {a}로 배움, 멈춘 중", f"C/own_codec_{a}_to_C2", ~talk)

    print("E. 채팅으로 배우고 실제로 친 비밀번호를 맞힘")
    for l, a in (("약 5분", "5min"), ("약 10분", "10min"), ("약 15분", "15min"), ("약 20분", "all")):
        show_typed(f"E1 {l}", f"E/e1_{a}")
        show_typed(f"E2 {l}", f"E/e2_{a}")
    show_typed("E3a 소리만", "E/e3_all")

    print("E + 방송 처리 (20분)")
    for l, c in (("압축만", "codec"), ("RNNoise", "rnnoise_codec"), ("게이트 다음 RNNoise", "gate_rnnoise_codec")):
        show_typed(f"E1 {l}", f"E/filter/{c}/e1_all")
        show_typed(f"E2 {l}", f"E/filter/{c}/e2_all")
    show_typed("E1 RNNoise 다음 게이트", "E/filter/rnnoise_gate_codec/e1_all")

    print("D. 방송을 거의 못 들은 공격자")
    for l, n in (("다른 키보드만", "D/D_kb_all"), ("연습 + 채팅 5분", "D/da_e2_D_kb"), ("연습 + 채팅 5분, 겹친 키 뺌", "D/da_e2_D_kb_nohammer"),
                 ("〃 방송용 압축", "D/filter/codec/da_e2_D_kb_nohammer"), ("〃 RNNoise + 압축", "D/filter/rnnoise_codec/da_e2_D_kb_nohammer")):
        show_typed(l, n)


if __name__ == "__main__":
    main()
