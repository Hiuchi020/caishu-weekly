#!/usr/bin/env python3
"""从 data/*.csv 打印每期周报里的核心数字（频次 / 遗漏 / 和值 / 跨度）。

不依赖任何第三方库，只读 CSV —— 这是刊物里所有数字的唯一来源。

    python3 scripts/report.py            # 全部彩种
    python3 scripts/report.py ssq        # 只看双色球
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WINDOW = 50

GAMES = {
    "ssq": ("双色球", 33, 16),
    "dlt": ("大乐透", 35, 12),
    "kl8": ("快乐8", 80, 0),
    "qlc": ("七乐彩", 30, 30),
    "3d": ("福彩3D", 9, 0),
    "pl3": ("排列3", 9, 0),
    "pl5": ("排列5", 9, 0),
}


def load(game: str) -> list[dict]:
    rows = []
    with (DATA / f"{game}.csv").open(encoding="utf-8") as f:
        for rec in csv.DictReader(f):
            reds = [int(x) for x in rec["reds"].split()] if rec.get("reds") else []
            blues = [int(x) for x in rec["blues"].split()] if rec.get("blues") else []
            rows.append({"issue": rec["issue"], "date": rec["date"],
                         "red": reds, "blue": blues,
                         "sales": rec.get("sales", ""), "pool": rec.get("pool", "")})
    rows.reverse()          # CSV 是新→旧，统一成 旧→新：末位 = 最新一期
    return rows


def freq(rows: list[dict], hi: int, lo: int = 1, key: str = "red") -> Counter:
    c = Counter({n: 0 for n in range(lo, hi + 1)})
    for r in rows:
        for n in r[key]:
            c[n] += 1
    return c


def gap(rows: list[dict], hi: int, lo: int = 1, key: str = "red") -> dict[int, int]:
    """距最近一次开出过了多少期（0 = 最新一期就开过）。"""
    out = {n: len(rows) for n in range(lo, hi + 1)}
    for i, r in enumerate(reversed(rows)):
        for n in r[key]:
            if out[n] == len(rows):
                out[n] = i
    return out


def analyse(game: str) -> str:
    name, red_max, blue_max = GAMES[game]
    lo = 0 if red_max == 9 else 1
    rows = load(game)[-WINDOW:]
    if not rows:
        return f"## {name}\n\n(没有数据)\n"
    rf = freq(rows, red_max, lo)
    rg = gap(rows, red_max, lo)
    sums = [sum(r["red"]) for r in rows if r["red"]]
    spans = [max(r["red"]) - min(r["red"]) for r in rows if r["red"]]
    last = rows[-1]
    ball = " ".join(f"{n:02d}" for n in last["red"])
    if last["blue"]:
        ball += " + " + " ".join(f"{n:02d}" for n in last["blue"])

    hot = ", ".join(f"{n:02d}({c})" for n, c in rf.most_common(6))
    cold = ", ".join(f"{n:02d}({c})" for n, c in sorted(rf.items(), key=lambda kv: kv[1])[:4])
    idle = ", ".join(f"{n:02d}({g}期)" for n, g in sorted(rg.items(), key=lambda kv: -kv[1])[:4])
    lines = [f"## {name} · 近 {len(rows)} 期", "",
             f"- 最新：`{last['issue']}` {last['date']} —— **{ball}**",
             f"- 热号：{hot}",
             f"- 冷号：{cold}",
             f"- 最长遗漏：{idle}"]
    if sums:
        lines.append(f"- 和值中枢 {round(sum(sums) / len(sums))}，跨度中枢 "
                     f"{round(sum(spans) / len(spans))}")
    if blue_max:
        bf = freq(rows, blue_max, 1, "blue")
        bg = gap(rows, blue_max, 1, "blue")
        bn, bc = bf.most_common(1)[0]
        lines.append(f"- 蓝球：最活跃 {bn:02d}（{bc} 次），遗漏最久 "
                     f"{max(bg, key=bg.get):02d}（{max(bg.values())} 期）")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    games = [argv[1]] if len(argv) > 1 else list(GAMES)
    print(f"# 彩数周报 · 数据摘要（窗口 {WINDOW} 期，数据自 data/*.csv）\n")
    for g in games:
        if g not in GAMES:
            raise SystemExit(f"未知彩种 {g}，可选：{', '.join(GAMES)}")
        print(analyse(g))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
