#!/usr/bin/env python3
"""
Marketing KPI Agent

Usage:
  python my_agent.py --data sample   # uses embedded sample dataset
  python my_agent.py --file data.csv # reads CSV with columns: impressions,clicks,conversions,cost,revenue

Produces a brief KPI summary, analysis, and marketing suggestions to stdout
and writes `marketing_report.md`.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List
import sys
import subprocess
from pathlib import Path as _Path


def calc_kpis(row: Dict[str, float]) -> Dict[str, float]:
    impressions = float(row.get("impressions", 0) or 0)
    clicks = float(row.get("clicks", 0) or 0)
    conversions = float(row.get("conversions", 0) or 0)
    cost = float(row.get("cost", 0) or 0)
    revenue = float(row.get("revenue", 0) or 0)

    ctr = (clicks / impressions) * 100 if impressions else 0.0
    cr = (conversions / clicks) * 100 if clicks else 0.0
    cpa = (cost / conversions) if conversions else float("inf")
    cpc = (cost / clicks) if clicks else float("inf")
    roas = (revenue / cost) if cost else float("inf")

    # return both uppercase and lowercase keys for compatibility with UI
    return {
        "impressions": impressions,
        "clicks": clicks,
        "conversions": conversions,
        "cost": cost,
        "revenue": revenue,
        "CTR": round(ctr, 2),
        "CR": round(cr, 2),
        "CPC": round(cpc, 2) if cpc != float("inf") else None,
        "CPA": round(cpa, 2) if cpa != float("inf") else None,
        "ROAS": round(roas, 2) if roas != float("inf") else None,
        # lowercase aliases used by `app.py`
        "ctr": round(ctr, 2),
        "cr": round(cr, 2),
        "cpc": round(cpc, 2) if cpc != float("inf") else None,
        "cpa": round(cpa, 2) if cpa != float("inf") else None,
        "roas": round(roas, 2) if roas != float("inf") else None,
    }


def analyze(kpis: Dict[str, float]) -> List[str]:
    notes: List[str] = []

    ctr = kpis.get("CTR", 0)
    cr = kpis.get("CR", 0)
    cpa = kpis.get("CPA")
    roas = kpis.get("ROAS")

    if ctr < 1:
        notes.append("CTR이 낮음(1% 미만): 광고 카피/타깃 재검토 권장")
    elif ctr < 2.5:
        notes.append("CTR 보통: 카피 A/B 테스트 및 이미지 개선 고려")
    else:
        notes.append("CTR 양호")

    if cr < 1:
        notes.append("전환율 낮음(1% 미만): 랜딩페이지 UX/오퍼 점검 필요")
    elif cr < 3:
        notes.append("전환율 보통: 폼 간소화 및 CTA 개선 권장")
    else:
        notes.append("전환율 양호")

    if cpa is None:
        notes.append("CPA 계산 불가: 전환 데이터 필요")
    else:
        if cpa > 100:
            notes.append(f"CPA가 높음({cpa}): 채널별 비용 최적화 필요")
        else:
            notes.append(f"CPA 적정 수준({cpa})")

    if roas is None:
        notes.append("ROAS 계산 불가: 비용/매출 데이터 확인 필요")
    else:
        if roas < 1:
            notes.append(f"ROAS가 1 미만({roas}): 캠페인 재평가 필요")
        elif roas < 3:
            notes.append(f"ROAS 보통({roas}): 타겟·크리에이티브 개선으로 향상 여지")
        else:
            notes.append(f"ROAS 우수({roas})")

    return notes


def suggestions(kpis: Dict[str, float]) -> List[str]:
    sugg: List[str] = []
    ctr = kpis.get("CTR", 0)
    cr = kpis.get("CR", 0)
    roas = kpis.get("ROAS")

    if ctr < 1:
        sugg.append("타겟팅 세그먼트 재정의 및 키워드 네거티브 추가")
        sugg.append("광고 제목과 설명을 3가지 버전으로 A/B 테스트")

    if cr < 2:
        sugg.append("랜딩페이지에서 불필요한 필드 제거 및 CTA 강조")
        sugg.append("구매 유도 요소(리뷰, 보증, 한정 혜택) 추가")

    if roas is not None and roas < 1:
        sugg.append("비용이 큰 채널 우선으로 예산 재분배 고려")
        sugg.append("고가치 오디언스 타겟 확대")

    # General suggestions
    sugg.append("캠페인별로 일주일 단위 성과 모니터링 자동화 권장")
    sugg.append("상위 3개 크리에이티브에 예산 집중 후 재분배")

    return sugg


def read_csv(path: Path) -> List[Dict[str, float]]:
    rows = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            # normalize keys to lowercase
            norm = {k.lower(): v for k, v in r.items()}
            rows.append(norm)
    return rows


def sample_data() -> List[Dict[str, float]]:
    return [
        {"impressions": 100000, "clicks": 1500, "conversions": 45, "cost": 2000, "revenue": 8000},
        {"impressions": 50000, "clicks": 600, "conversions": 6, "cost": 1200, "revenue": 2000},
    ]


def render_report(all_kpis: List[Dict[str, float]], analyses: List[List[str]], sugs: List[List[str]]) -> str:
    lines = ["# Marketing KPI Report", ""]
    for i, k in enumerate(all_kpis, 1):
        lines.append(f"## Dataset {i}")
        lines.append("")
        lines.append("### KPIs")
        for key in ["impressions", "clicks", "conversions", "cost", "revenue", "CTR", "CR", "CPC", "CPA", "ROAS"]:
            if key in k:
                lines.append(f"- {key}: {k[key]}")
        lines.append("")
        lines.append("### Analysis")
        for note in analyses[i - 1]:
            lines.append(f"- {note}")
        lines.append("")
        lines.append("### Suggestions")
        for s in sugs[i - 1]:
            lines.append(f"- {s}")
        lines.append("")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="Marketing KPI Agent")
    p.add_argument("--file", help="CSV file with marketing metrics")
    p.add_argument("--data", choices=["sample"], help="use sample data")
    p.add_argument("--serve", action="store_true", help="Launch Streamlit app (app.py)")
    args = p.parse_args()

    # Serve Streamlit app if requested
    if getattr(args, "serve", False):
        app_path = _Path("app.py")
        if not app_path.exists():
            print(f"{app_path.resolve()}가 존재하지 않습니다. 먼저 `app.py`를 생성하세요.")
            return

        # try running via `python -m streamlit run app.py` so it works without PATH
        cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
        try:
            subprocess.run(cmd)
        except FileNotFoundError:
            print("Streamlit을 찾을 수 없습니다. 다음 명령으로 설치하세요:")
            print(f"{sys.executable} -m pip install -r requirements.txt")
        return

    if args.data == "sample":
        datasets = sample_data()
    elif args.file:
        datasets = read_csv(Path(args.file))
    else:
        print("No input provided. Run with --data sample or --file data.csv")
        return

    all_kpis = []
    analyses = []
    sugs = []
    for row in datasets:
        k = calc_kpis(row)
        a = analyze(k)
        s = suggestions(k)
        all_kpis.append(k)
        analyses.append(a)
        sugs.append(s)

    report = render_report(all_kpis, analyses, sugs)
    out = Path("marketing_report.md")
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nReport written to {out.resolve()}")


if __name__ == "__main__":
    main()
