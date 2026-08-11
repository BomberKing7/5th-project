#!/usr/bin/env python3
"""Export charts, tables, and animations into presentation/ for PDF/slides."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metrics import load_all  # noqa: E402

CHARTS = [
    ("01_chart_aodv_comparison.png", "01_chart_aodv_comparison.png", "AODV performance"),
    ("02_chart_olsr_comparison.png", "02_chart_olsr_comparison.png", "OLSR performance"),
    ("03_chart_broadcast.png", "03_chart_broadcast.png", "Broadcast stress test"),
    ("04_chart_attack_impact.png", "04_chart_attack_impact.png", "Blackhole attack impact"),
    ("05_chart_routing_comparison.png", "05_chart_routing_comparison.png", "AODV vs OLSR"),
    ("06_chart_security_overhead.png", "06_chart_security_overhead.png", "Security overhead"),
    ("07_dashboard_summary.png", "07_dashboard_summary.png", "Executive dashboard"),
]

ANIMATIONS = [
    ("aman-anim-aodv.xml", "network_animation_01_baseline.gif"),
    ("aman-anim-aodv-blackhole.xml", "network_animation_02_blackhole.gif"),
    ("aman-anim-aodv-secure-blackhole.xml", "network_animation_03_ids_active.gif"),
]


def capture_analysis(results_dir: Path, sim_time: float, broadcast_time: float) -> str:
    metrics = load_all(results_dir, sim_time, broadcast_time)
    lines = [f"Generated: {datetime.now().isoformat(timespec='seconds')}", ""]
    for title, keys in [
        ("AODV Results", ["aodv_base", "aodv_sec", "aodv_bh", "aodv_ids"]),
        ("OLSR Results", ["olsr_base", "olsr_sec", "olsr_bh", "olsr_ids"]),
    ]:
        rows = [metrics[k] for k in keys if k in metrics]
        if not rows:
            continue
        lines += ["=" * 72, title, "=" * 72]
        lines.append(f"{'Scenario':<28} {'PDR%':>7} {'Delay':>10} {'kbps':>8}")
        lines.append("-" * 72)
        for r in rows:
            lines.append(f"{r['label']:<28} {r['pdr']:>7.2f} {r['delay']:>10.4f} {r['throughput']:>8.2f}")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Export presentation assets")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--output-dir", type=Path, default=Path("presentation"))
    parser.add_argument("--time", type=float, default=300.0)
    parser.add_argument("--broadcast-time", type=float, default=120.0)
    parser.add_argument("--skip-animations", action="store_true")
    parser.add_argument("--anim-duration", type=float, default=30.0)
    parser.add_argument("--anim-fps", type=int, default=6)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    results = args.results_dir if args.results_dir.is_absolute() else root / args.results_dir
    out = args.output_dir if args.output_dir.is_absolute() else root / args.output_dir
    assets = out / "assets"
    docs = out / "docs"

    if assets.exists():
        shutil.rmtree(assets)
    assets.mkdir(parents=True)
    if docs.exists() and not docs.is_dir():
        docs.unlink()
    docs.mkdir(parents=True, exist_ok=True)

    copied = []
    for src_name, dst_name, caption in CHARTS:
        src = results / src_name
        if src.exists():
            dst = assets / dst_name
            shutil.copy2(src, dst)
            copied.append((dst_name, caption))

    if not args.skip_animations:
        netanim_script = root / "scripts" / "netanim_to_video.py"
        python = root / ".venv" / "bin" / "python"
        if not python.exists():
            python = Path(sys.executable)
        for xml_name, gif_name in ANIMATIONS:
            xml = results / xml_name
            if not xml.exists():
                continue
            gif = assets / gif_name
            env = os.environ.copy()
            env["MPLCONFIGDIR"] = str(root / ".matplotlib")
            subprocess.run([
                str(python), str(netanim_script), str(xml),
                "-o", str(gif), "--fps", str(args.anim_fps),
                "--duration", str(args.anim_duration),
            ], check=True, env=env)

    analysis_text = capture_analysis(results, args.time, args.broadcast_time)
    (docs / "results_table.txt").write_text(analysis_text, encoding="utf-8")

    summary = results / "results_summary.md"
    if summary.exists():
        shutil.copy2(summary, docs / "results_summary.md")

    index = [
        "PRESENTATION PACKAGE", "=" * 40,
        f"Generated: {datetime.now().isoformat(timespec='seconds')}", "",
        "CHARTS (use in slides/PDF):",
    ]
    for name, cap in copied:
        index.append(f"  assets/{name}  —  {cap}")
    index += ["", "DOCS:", "  docs/results_table.txt", "  docs/results_summary.md"]
    (out / "INDEX.txt").write_text("\n".join(index) + "\n", encoding="utf-8")

    print(f"[Done] {out}  ({len(copied)} charts)")


if __name__ == "__main__":
    main()
