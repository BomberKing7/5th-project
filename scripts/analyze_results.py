#!/usr/bin/env python3
"""Analyze NS-3 FlowMonitor results with presentation-ready insights."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from metrics import load_all, SCENARIOS

GROUPS = [
    {
        "title": "AODV Results — Emergency Operations Zone (240m radius)",
        "keys": ["aodv_base", "aodv_sec", "aodv_bh", "aodv_ids"],
        "base": "aodv_base",
        "secure": "aodv_sec",
        "blackhole": "aodv_bh",
        "ids": "aodv_ids",
    },
    {
        "title": "OLSR Results — Emergency Operations Zone (240m radius)",
        "keys": ["olsr_base", "olsr_sec", "olsr_bh", "olsr_ids"],
        "base": "olsr_base",
        "secure": "olsr_sec",
        "blackhole": "olsr_bh",
        "ids": "olsr_ids",
    },
]


def print_table(title: str, rows: list[dict]):
    print("\n" + "=" * 78)
    print(f"  {title}")
    print("=" * 78)
    print(f"  {'Scenario':<28} {'PDR%':>7} {'Loss%':>7} {'Delay(s)':>9} {'kbps':>8} {'Packets':>12}")
    print("-" * 78)
    for r in rows:
        pkts = f"{r['rx']}/{r['tx']}"
        print(
            f"  {r['label']:<28} {r['pdr']:>7.2f} {r['loss_pct']:>7.2f} "
            f"{r['delay']:>9.4f} {r['throughput']:>8.2f} {pkts:>12}"
        )
    print("=" * 78)


def pct_change(new: float, old: float) -> float:
    if old == 0:
        return 0.0
    return (new - old) / old * 100.0


def write_summary_md(metrics: dict, out: Path):
    lines = ["# Simulation Results Summary\n"]
    for g in GROUPS:
        rows = [metrics[k] for k in g["keys"] if k in metrics]
        if not rows:
            continue
        lines.append(f"## {g['title']}\n")
        lines.append("| Scenario | PDR % | Delay (s) | Throughput (kbps) |")
        lines.append("|---|---:|---:|---:|")
        for r in rows:
            lines.append(f"| {r['label']} | {r['pdr']:.2f} | {r['delay']:.4f} | {r['throughput']:.2f} |")
        lines.append("")

        base = metrics.get(g["base"])
        sec = metrics.get(g["secure"])
        bh = metrics.get(g["blackhole"])
        ids = metrics.get(g["ids"])
        if base and sec:
            lines.append(f"- **Security overhead:** PDR {sec['pdr'] - base['pdr']:+.2f}%, "
                           f"delay {sec['delay'] - base['delay']:+.4f}s")
        if bh and ids:
            lines.append(f"- **IDS recovery:** PDR {ids['pdr'] - bh['pdr']:+.2f}% "
                           f"(from {bh['pdr']:.1f}% to {ids['pdr']:.1f}%)")
        if base and bh:
            lines.append(f"- **Attack damage:** PDR dropped {base['pdr'] - bh['pdr']:.2f}% under blackhole")
        lines.append("")

    if "aodv_base" in metrics and "olsr_base" in metrics:
        ab, ob = metrics["aodv_base"], metrics["olsr_base"]
        lines.append("## Routing Recommendation\n")
        winner = "OLSR" if ob["pdr"] >= ab["pdr"] else "AODV"
        lines.append(f"- **Best baseline PDR:** {winner} ({max(ab['pdr'], ob['pdr']):.1f}%)")
        lines.append(f"- **Lowest delay:** {'OLSR' if ob['delay'] < ab['delay'] else 'AODV'} "
                     f"({min(ab['delay'], ob['delay']):.4f}s)")
        if "olsr_ids" in metrics and "olsr_bh" in metrics:
            rec = metrics["olsr_ids"]["pdr"] - metrics["olsr_bh"]["pdr"]
            lines.append(f"- **Recommended config:** OLSR + Security + IDS (recovery +{rec:.1f}% PDR under attack)")
        lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Analyze Aman FlowMonitor XML files")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--time", type=float, default=300.0)
    parser.add_argument("--broadcast-time", type=float, default=120.0)
    parser.add_argument("--export-md", type=Path, default=None)
    args = parser.parse_args()

    metrics = load_all(args.results_dir, args.time, args.broadcast_time)
    if not metrics:
        print("No results found. Run ./run_scenarios.sh first.")
        sys.exit(1)

    for g in GROUPS:
        rows = [metrics[k] for k in g["keys"] if k in metrics]
        if rows:
            print_table(g["title"], rows)
            base = metrics.get(g["base"])
            sec = metrics.get(g["secure"])
            bh = metrics.get(g["blackhole"])
            ids = metrics.get(g["ids"])

            if base and sec:
                print("\n  Security layer impact:")
                print(f"    PDR change     : {sec['pdr'] - base['pdr']:+.2f}%  "
                      f"({pct_change(sec['pdr'], base['pdr']):+.1f}% relative)")
                print(f"    Delay change   : {sec['delay'] - base['delay']:+.4f} s")
                print(f"    Throughput     : {sec['throughput'] - base['throughput']:+.2f} kbps")

            if base and bh:
                print("\n  Blackhole attack impact:")
                print(f"    PDR drop       : {base['pdr'] - bh['pdr']:.2f}%  "
                      f"(baseline {base['pdr']:.1f}% -> attack {bh['pdr']:.1f}%)")
                print(f"    Delay increase : {bh['delay'] - base['delay']:+.4f} s")

            if bh and ids:
                print("\n  IDS effectiveness:")
                print(f"    PDR recovery   : {ids['pdr'] - bh['pdr']:+.2f}%")
                print(f"    Final PDR      : {ids['pdr']:.1f}% (with security + IDS)")
            print()

    if "broadcast" in metrics:
        b = metrics["broadcast"]
        print("=" * 78)
        print("  Broadcast Stress Test — 100 units near command centre")
        print("=" * 78)
        print(f"  PDR: {b['pdr']:.2f}%   Delay: {b['delay']:.4f}s   Throughput: {b['throughput']:.2f} kbps")
        print("=" * 78)

    md_out = args.export_md or (args.results_dir / "results_summary.md")
    write_summary_md(metrics, md_out)
    print(f"\n[OK] Summary exported: {md_out}")


if __name__ == "__main__":
    main()
