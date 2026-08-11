#!/usr/bin/env python3
"""Publication-quality charts for the Aman emergency MANET project."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from metrics import load_all

# Presentation palette
C_BASE = "#2563eb"
C_SECURE = "#16a34a"
C_ATTACK = "#dc2626"
C_IDS = "#ea580c"
C_AODV = "#1d4ed8"
C_OLSR = "#7c3aed"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "#fafafa",
    "axes.edgecolor": "#cccccc",
    "axes.labelsize": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "font.family": "sans-serif",
})


def _annotate_bars(ax, bars, fmt="{:.1f}", offset=0.02):
    ymax = ax.get_ylim()[1] if ax.get_ylim()[1] > 0 else 1
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + ymax * offset,
            fmt.format(h),
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
        )


def _protocol_panel(metrics: dict, protocol: str, title: str, colors: list, out: Path):
    keys = [f"{protocol}_base", f"{protocol}_sec", f"{protocol}_bh", f"{protocol}_ids"]
    labels = [metrics[k]["label"].replace(f"{protocol.upper()} ", "") for k in keys if k in metrics]
    if not labels:
        return None

    pdr = [metrics[k]["pdr"] for k in keys if k in metrics]
    delay = [metrics[k]["delay"] for k in keys if k in metrics]
    thr = [metrics[k]["throughput"] for k in keys if k in metrics]

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    fig.suptitle(title, fontsize=15, fontweight="bold", y=1.02)

    x = np.arange(len(labels))
    bars0 = axes[0].bar(x, pdr, color=colors[: len(labels)], edgecolor="white", linewidth=1.2)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels, rotation=12, ha="right")
    axes[0].set_ylabel("PDR (%)")
    axes[0].set_title("Packet Delivery Ratio")
    axes[0].set_ylim(0, max(pdr) * 1.25 if pdr else 100)
    axes[0].axhline(pdr[0], color=C_BASE, linestyle="--", alpha=0.45, label="Baseline")
    axes[0].grid(axis="y", linestyle=":", alpha=0.6)
    _annotate_bars(axes[0], bars0, fmt="{:.1f}%")

    bars1 = axes[1].bar(x, delay, color=colors[: len(labels)], edgecolor="white", linewidth=1.2)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, rotation=12, ha="right")
    axes[1].set_ylabel("Seconds")
    axes[1].set_title("Avg End-to-End Delay")
    axes[1].set_ylim(0, max(delay) * 1.3 if delay else 1)
    axes[1].grid(axis="y", linestyle=":", alpha=0.6)
    _annotate_bars(axes[1], bars1, fmt="{:.3f}")

    bars2 = axes[2].bar(x, thr, color=colors[: len(labels)], edgecolor="white", linewidth=1.2)
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(labels, rotation=12, ha="right")
    axes[2].set_ylabel("kbps")
    axes[2].set_title("Throughput")
    axes[2].set_ylim(0, max(thr) * 1.25 if thr else 1)
    axes[2].grid(axis="y", linestyle=":", alpha=0.6)
    _annotate_bars(axes[2], bars2, fmt="{:.1f}")

    plt.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_attack_impact(metrics: dict, out: Path):
    """PDR drop caused by blackhole — side-by-side AODV vs OLSR."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    protos = []
    base_pdr, atk_pdr, ids_pdr = [], [], []

    for p, name in [("aodv", "AODV"), ("olsr", "OLSR")]:
        bk, ba, bi = f"{p}_base", f"{p}_bh", f"{p}_ids"
        if bk in metrics and ba in metrics:
            protos.append(name)
            base_pdr.append(metrics[bk]["pdr"])
            atk_pdr.append(metrics[ba]["pdr"])
            ids_pdr.append(metrics[bi]["pdr"] if bi in metrics else 0)

    if not protos:
        plt.close(fig)
        return None

    x = np.arange(len(protos))
    w = 0.25
    b1 = ax.bar(x - w, base_pdr, w, label="Baseline", color=C_BASE, edgecolor="white")
    b2 = ax.bar(x, atk_pdr, w, label="Under Blackhole", color=C_ATTACK, edgecolor="white")
    b3 = ax.bar(x + w, ids_pdr, w, label="IDS + Security", color=C_IDS, edgecolor="white")

    ax.set_ylabel("PDR (%)")
    ax.set_title("Blackhole Attack Impact on Packet Delivery", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticks(x)
    ax.set_xticklabels(protos)
    ax.legend(loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.set_ylim(0, max(base_pdr + ids_pdr) * 1.2)

    for bars in (b1, b2, b3):
        _annotate_bars(ax, bars, fmt="{:.1f}%", offset=0.015)

    # Drop annotation
    for i, (b, a) in enumerate(zip(base_pdr, atk_pdr)):
        drop = b - a
        ax.annotate(
            f"Drop: {drop:.1f}%",
            xy=(i, a),
            xytext=(i + 0.35, a + 3),
            fontsize=9,
            color=C_ATTACK,
            arrowprops=dict(arrowstyle="->", color=C_ATTACK, lw=1.2),
        )

    plt.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_routing_comparison(metrics: dict, out: Path):
    """Grouped bar: AODV vs OLSR across all scenario types."""
    scenario_keys = ["base", "sec", "bh", "ids"]
    scenario_labels = ["Baseline", "+ Security", "+ Blackhole", "+ IDS"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.suptitle("Routing Protocol Comparison — AODV vs OLSR", fontsize=14, fontweight="bold")

    x = np.arange(len(scenario_keys))
    w = 0.35

    for ax, metric, ylabel, title in zip(
        axes,
        ["pdr", "delay", "throughput"],
        ["PDR (%)", "Delay (s)", "Throughput (kbps)"],
        ["Packet Delivery Ratio", "End-to-End Delay", "Throughput"],
    ):
        aodv_vals = [metrics.get(f"aodv_{k}", {}).get(metric, 0) for k in scenario_keys]
        olsr_vals = [metrics.get(f"olsr_{k}", {}).get(metric, 0) for k in scenario_keys]
        b1 = ax.bar(x - w / 2, aodv_vals, w, label="AODV", color=C_AODV, edgecolor="white")
        b2 = ax.bar(x + w / 2, olsr_vals, w, label="OLSR", color=C_OLSR, edgecolor="white")
        ax.set_xticks(x)
        ax.set_xticks(x)
        ax.set_xticklabels(scenario_labels, rotation=15, ha="right")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.legend(fontsize=8)
        ax.grid(axis="y", linestyle=":", alpha=0.6)
        ymax = max(aodv_vals + olsr_vals + [0.001])
        ax.set_ylim(0, ymax * 1.22)
        fmt = "{:.1f}%" if metric == "pdr" else ("{:.3f}" if metric == "delay" else "{:.1f}")
        _annotate_bars(ax, b1, fmt=fmt, offset=0.02)
        _annotate_bars(ax, b2, fmt=fmt, offset=0.02)

    plt.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_security_overhead(metrics: dict, out: Path):
    """Delta from baseline when security is enabled."""
    fig, ax = plt.subplots(figsize=(8, 5))
    labels, pdr_delta, delay_delta = [], [], []

    for p, name in [("aodv", "AODV"), ("olsr", "OLSR")]:
        bk, sk = f"{p}_base", f"{p}_sec"
        if bk in metrics and sk in metrics:
            labels.append(name)
            pdr_delta.append(metrics[sk]["pdr"] - metrics[bk]["pdr"])
            delay_delta.append(metrics[sk]["delay"] - metrics[bk]["delay"])

    if not labels:
        plt.close(fig)
        return None

    x = np.arange(len(labels))
    w = 0.35
    accent = "#f59e0b"
    ax.bar(x - w / 2, pdr_delta, w, label="PDR change (%)", color=C_SECURE, edgecolor="white")
    ax2 = ax.twinx()
    ax2.bar(x + w / 2, delay_delta, w, label="Delay change (s)", color=accent, edgecolor="white")

    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("PDR change (%)", color=C_SECURE)
    ax2.set_ylabel("Delay change (s)", color="#f59e0b")
    ax.set_title("Security Layer Overhead (vs Baseline)", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    lines1, lab1 = ax.get_legend_handles_labels()
    lines2, lab2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, lab1 + lab2, loc="upper right")

    plt.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_dashboard(metrics: dict, out: Path):
    """Single-slide summary dashboard for presentation."""
    fig = plt.figure(figsize=(16, 9))
    gs = fig.add_gridspec(2, 3, hspace=0.38, wspace=0.32)
    fig.suptitle(
        "Emergency MANET Simulation — Executive Summary",
        fontsize=17,
        fontweight="bold",
        y=0.98,
    )

    # PDR comparison
    ax1 = fig.add_subplot(gs[0, :2])
    keys = ["aodv_base", "aodv_bh", "aodv_ids", "olsr_base", "olsr_bh", "olsr_ids"]
    labels = [metrics[k]["label"].replace("Baseline", "Base") for k in keys if k in metrics]
    vals = [metrics[k]["pdr"] for k in keys if k in metrics]
    colors = [C_AODV, C_ATTACK, C_IDS, C_OLSR, C_ATTACK, C_IDS][: len(vals)]
    bars = ax1.bar(range(len(vals)), vals, color=colors, edgecolor="white")
    ax1.set_xticks(range(len(labels)))
    ax1.set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    ax1.set_ylabel("PDR (%)")
    ax1.set_title("Packet Delivery Ratio — Key Scenarios")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    _annotate_bars(ax1, bars, fmt="{:.1f}%")

    # Legend
    ax1.legend(
        handles=[
            mpatches.Patch(color=C_AODV, label="AODV"),
            mpatches.Patch(color=C_OLSR, label="OLSR"),
            mpatches.Patch(color=C_ATTACK, label="Blackhole"),
            mpatches.Patch(color=C_IDS, label="IDS Active"),
        ],
        loc="upper right",
        fontsize=8,
    )

    # Stats box
    ax2 = fig.add_subplot(gs[0, 2])
    ax2.axis("off")
    if "aodv_base" in metrics and "aodv_bh" in metrics:
        atk_drop = metrics["aodv_base"]["pdr"] - metrics["aodv_bh"]["pdr"]
    else:
        atk_drop = 0
    if "olsr_bh" in metrics and "olsr_ids" in metrics:
        ids_gain = metrics["olsr_ids"]["pdr"] - metrics["olsr_bh"]["pdr"]
    else:
        ids_gain = 0
    txt = (
        f"Network: 51 nodes\n"
        f"Op. zone: 240m x 240m\n"
        f"Centre: Command post\n\n"
        f"AODV baseline PDR:\n  {metrics.get('aodv_base', {}).get('pdr', 0):.1f}%\n\n"
        f"OLSR baseline PDR:\n  {metrics.get('olsr_base', {}).get('pdr', 0):.1f}%\n\n"
        f"Attack PDR drop (AODV):\n  {atk_drop:.1f}%\n\n"
        f"IDS recovery (OLSR):\n  +{ids_gain:.1f}%"
    )
    ax2.text(
        0.05, 0.95, txt, transform=ax2.transAxes,
        fontsize=10, verticalalignment="top",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#eef2ff", edgecolor=C_AODV),
        family="monospace",
    )
    ax2.set_title("Key Findings", fontweight="bold")

    # Delay chart
    ax3 = fig.add_subplot(gs[1, 0])
    for p, c, mk in [("aodv", C_AODV, "o"), ("olsr", C_OLSR, "s")]:
        ys = [metrics.get(f"{p}_{k}", {}).get("delay", 0) for k in ["base", "sec", "bh", "ids"]]
        ax3.plot(["Base", "Sec", "BH", "IDS"], ys, marker=mk, color=c, label=p.upper(), linewidth=2)
    ax3.set_ylabel("Delay (s)")
    ax3.set_title("Delay Trend")
    ax3.legend(fontsize=8)
    ax3.grid(linestyle=":", alpha=0.5)

    # Throughput chart
    ax4 = fig.add_subplot(gs[1, 1])
    for p, c in [("aodv", C_AODV), ("olsr", C_OLSR)]:
        ys = [metrics.get(f"{p}_{k}", {}).get("throughput", 0) for k in ["base", "sec", "bh", "ids"]]
        ax4.plot(["Base", "Sec", "BH", "IDS"], ys, marker="D", color=c, label=p.upper(), linewidth=2)
    ax4.set_ylabel("kbps")
    ax4.set_title("Throughput Trend")
    ax4.legend(fontsize=8)
    ax4.grid(linestyle=":", alpha=0.5)

    # Broadcast
    ax5 = fig.add_subplot(gs[1, 2])
    if "broadcast" in metrics:
        b = metrics["broadcast"]
        ax5.bar(["PDR", "Delay x10", "Throughput"], [b["pdr"], b["delay"] * 10, b["throughput"]],
                color=["#0891b2", "#0891b2", "#0891b2"], edgecolor="white")
        ax5.set_title("Broadcast Stress (100 units)")
        ax5.text(0, b["pdr"] + 1, f"{b['pdr']:.1f}%", ha="center", fontweight="bold")
        ax5.grid(axis="y", linestyle=":", alpha=0.5)
    else:
        ax5.text(0.5, 0.5, "No broadcast data", ha="center", transform=ax5.transAxes)

    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def main():
    parser = argparse.ArgumentParser(description="Generate presentation charts")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--time", type=float, default=300.0)
    parser.add_argument("--broadcast-time", type=float, default=120.0)
    parser.add_argument("--output", type=Path, default=Path("simulation_analysis.png"))
    parser.add_argument("--no-show", action="store_true")
    args = parser.parse_args()

    metrics = load_all(args.results_dir, args.time, args.broadcast_time)
    if not metrics:
        print("No results found. Run ./run_scenarios.sh first.")
        raise SystemExit(1)

    colors4 = [C_BASE, C_SECURE, C_ATTACK, C_IDS]
    outputs = []

    for name, fn, kwargs in [
        ("01_chart_aodv_comparison.png", _protocol_panel, dict(
            metrics=metrics, protocol="aodv",
            title="AODV — Emergency MANET Performance",
            colors=colors4,
        )),
        ("02_chart_olsr_comparison.png", _protocol_panel, dict(
            metrics=metrics, protocol="olsr",
            title="OLSR — Emergency MANET Performance",
            colors=colors4,
        )),
        ("04_chart_attack_impact.png", plot_attack_impact, dict(metrics=metrics)),
        ("05_chart_routing_comparison.png", plot_routing_comparison, dict(metrics=metrics)),
        ("06_chart_security_overhead.png", plot_security_overhead, dict(metrics=metrics)),
        ("07_dashboard_summary.png", plot_dashboard, dict(metrics=metrics)),
    ]:
        out = args.results_dir / name
        result = fn(out=out, **kwargs)
        if result:
            outputs.append(result)
            print(f"[OK] {result}")

    if "broadcast" in metrics:
        fig, ax = plt.subplots(figsize=(7, 5))
        b = metrics["broadcast"]
        ax.bar(["PDR (%)", "Delay (s)", "Throughput (kbps)"],
               [b["pdr"], b["delay"], b["throughput"]],
               color=["#0891b2", "#0e7490", "#155e75"], edgecolor="white")
        ax.set_title("Emergency Broadcast — 100 Field Units", fontweight="bold")
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        out = args.results_dir / "03_chart_broadcast.png"
        fig.savefig(out, dpi=200, bbox_inches="tight")
        plt.close(fig)
        outputs.append(out)
        print(f"[OK] {out}")

    legacy = args.results_dir / "simulation_analysis.png"
    aodv = args.results_dir / "01_chart_aodv_comparison.png"
    if aodv.exists():
        shutil.copy(aodv, legacy)
        print(f"[OK] {legacy}")

    print(f"\nGenerated {len(outputs)} charts in {args.results_dir}")


if __name__ == "__main__":
    main()
