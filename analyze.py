#!/usr/bin/env python3
"""
內容數據分析範例（零依賴，合成資料）。

重點不是數字大小，是方法：
  1. 成長率一律附基準值（由 X 成長至 Y），不只報百分比
  2. 標明小樣本，不把個人實驗包裝成商業成效
  3. 看續看率與流量來源，不只看觀看數

用法：python analyze.py            # 用內建合成資料產生報告
      python analyze.py data.csv   # 用自己的 CSV（欄位見 README）
"""
from __future__ import annotations

import argparse
import csv
import random
import statistics
import sys
from pathlib import Path


def synthetic_rows(days: int = 28, seed: int = 42) -> list[dict]:
    """合成範例資料：量級接近小型頻道，非任何真實頻道數據。"""
    rng = random.Random(seed)
    rows = []
    base = 120
    for d in range(1, days + 1):
        growth = 1 + (d / days) * 2.15  # 模擬逐步成長
        impressions = int(base * growth * rng.uniform(0.8, 1.25))
        ctr = rng.uniform(0.03, 0.07)
        views = int(impressions * ctr * rng.uniform(1.5, 2.5))
        rows.append({
            "day": d, "impressions": impressions, "views": views,
            "ctr": round(ctr, 4),
            "avg_view_seconds": round(rng.uniform(12, 22), 1),
            "search_share": round(rng.uniform(0.02, 0.3), 3),
        })
    return rows


def load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except (TypeError, ValueError):
                pass
    return rows


def report(rows: list[dict]) -> str:
    half = len(rows) // 2
    first, second = rows[:half], rows[half:]
    imp_a = sum(r["impressions"] for r in first)
    imp_b = sum(r["impressions"] for r in second)
    growth = (imp_b - imp_a) / imp_a * 100 if imp_a else 0
    lines = [
        "# 內容數據分析報告（範例）",
        "",
        f"- 期間：{len(rows)} 天（小樣本，結論僅供迭代參考）",
        f"- 總觀看：{int(sum(r['views'] for r in rows)):,}",
        f"- 曝光成長：前半段 {int(imp_a):,} → 後半段 {int(imp_b):,}（{growth:+.0f}%，附基準值）",
        f"- 平均點閱率：{statistics.mean(r['ctr'] for r in rows) * 100:.1f}%",
        f"- 平均觀看秒數：{statistics.mean(r['avg_view_seconds'] for r in rows):.1f} 秒",
        f"- 搜尋流量占比（平均）：{statistics.mean(r['search_share'] for r in rows) * 100:.1f}%",
        "",
        "## 解讀原則",
        "- 成長率必須附基準值，否則百分比沒有意義。",
        "- 小樣本不推論商業成效，只用來決定下一支內容的標題/封面迭代方向。",
        "- 觀看數之外同時看點閱率、續看與流量來源，避免被單一指標誤導。",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="內容數據分析")
    ap.add_argument("csv", nargs="?", help="自己的 CSV；省略則用合成範例資料")
    args = ap.parse_args()
    rows = load_csv(Path(args.csv)) if args.csv else synthetic_rows()
    print(report(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
