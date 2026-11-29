from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.demo_data import generate_demo_flow
from src.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Shanghai MetroFlow analysis and visualization")
    parser.add_argument("--flow", type=Path, default=Path("data/raw/metroData_InOutFlow.csv"))
    parser.add_argument("--stations", type=Path, default=Path("data/raw/stationInfo.csv"))
    parser.add_argument("--weather", type=Path, default=Path("data/raw/shanghai_weatherDaily.csv"))
    parser.add_argument("--calendar", type=Path, default=Path("data/raw/workday_calendar.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs"))
    parser.add_argument("--clusters", type=int, default=4)
    parser.add_argument("--demo-days", type=int, default=35)
    args = parser.parse_args()
    flow = args.flow
    if not flow.exists():
        flow = Path("data/raw/demo_InOutFlow.csv")
        print(f"未发现官方客流文件，生成可复现演示数据: {flow}")
        generate_demo_flow(args.stations, flow, args.demo_days)
    report = run_pipeline(flow, args.stations, args.weather, args.calendar, args.output, args.clusters)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"分析完成，结果目录: {args.output.resolve()}")


if __name__ == "__main__":
    main()

