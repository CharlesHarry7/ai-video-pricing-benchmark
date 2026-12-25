#!/usr/bin/env python3
"""Zero-dependency CLI estimator for 2026 AI video generation costs."""
import argparse
import csv
from pathlib import Path

RATES = {
    "trial_pack": 4.9 / 375,
    "pro_pack": 99.9 / 9000,
    "pro_monthly": 34.9 / 3600,
    "pro_yearly": 322.8 / 43200,
}

def main() -> None:
    parser = argparse.ArgumentParser(description="Compare 2026 AI video model clip costs.")
    parser.add_argument("--seconds", type=int, default=5, help="Clip length in seconds (default: 5)")
    parser.add_argument("--clips", type=int, default=1, help="Number of clips (default: 1)")
    parser.add_argument("--resolution", type=str, default="", help="Filter resolution (480p, 720p, 1080p, 2k, 4k)")
    parser.add_argument("--audio", action="store_true", help="Only show models with native audio")
    args = parser.parse_args()

    csv_path = Path(__file__).parent / "data" / "video-model-costs-2026.csv"
    rows = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if args.resolution and row["resolution"].lower() != args.resolution.lower():
                continue
            if args.audio and row["native_audio"].lower() != "true":
                continue
            sec = max(args.seconds, int(row["min_seconds"]))
            credits = int(row["credits_per_sec"]) * sec * args.clips
            rows.append({
                "model": row["model"],
                "res": row["resolution"],
                "audio": "yes" if row["native_audio"] == "true" else "no",
                "credits": credits,
                "pack_high": credits * RATES["trial_pack"],
                "pack_low": credits * RATES["pro_pack"],
                "pro_yr": credits * RATES["pro_yearly"],
            })

    rows.sort(key=lambda r: r["credits"])
    print(f"Estimated cost for {args.clips} x {args.seconds}s clip(s) (live rates via aivd.ai/video-cost-calculator):\n")
    print(f"{'Model':<20} {'Res':<6} {'Audio':<6} {'Credits':>8} {'Pack ($)':>16} {'Pro Yr ($)':>11}")
    print("-" * 73)
    for r in rows:
        pack_str = f"${r['pack_low']:.2f}-${r['pack_high']:.2f}"
        print(f"{r['model']:<20} {r['res']:<6} {r['audio']:<6} {r['credits']:>8,} {pack_str:>16} ${r['pro_yr']:>10.2f}")

if __name__ == "__main__":
    main()
