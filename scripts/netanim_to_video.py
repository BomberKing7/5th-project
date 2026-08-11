#!/usr/bin/env python3
"""
Convert NS-3 NetAnim XML into an animated GIF/MP4.

Your simulation already writes files like results/aman-anim-aodv.xml.
This script turns them into a watchable network animation video.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter


def parse_netanim(path: Path, max_packets: int | None = 8000):
    """Parse NetAnim XML into node states and packet events."""
    nodes: dict[int, dict] = {}
    packet_sources: dict[str, tuple[int, float]] = {}
    packet_events: list[tuple[float, int, int]] = []
    descriptions: dict[int, str] = {}
    max_time = 0.0

    for event, elem in ET.iterparse(path, events=("end",)):
        tag = elem.tag
        if tag == "node":
            nid = int(elem.get("id", -1))
            nodes[nid] = {
                "x": float(elem.get("locX", 0)),
                "y": float(elem.get("locY", 0)),
                "r": 0.2,
                "g": 0.4,
                "b": 1.0,
            }
        elif tag == "nu":
            prop = elem.get("p")
            nid = int(elem.get("id", -1))
            t = float(elem.get("t", 0))
            max_time = max(max_time, t)
            nodes.setdefault(nid, {"x": 500.0, "y": 500.0, "r": 0.2, "g": 0.4, "b": 1.0})

            if prop == "p":
                nodes[nid]["x"] = float(elem.get("x", nodes[nid]["x"]))
                nodes[nid]["y"] = float(elem.get("y", nodes[nid]["y"]))
                nodes[nid]["t"] = t
            elif prop == "c":
                nodes[nid]["r"] = int(elem.get("r", 0)) / 255.0
                nodes[nid]["g"] = int(elem.get("g", 0)) / 255.0
                nodes[nid]["b"] = int(elem.get("b", 0)) / 255.0
            elif prop == "d":
                descriptions[nid] = elem.get("descr", f"Node {nid}")
        elif tag == "pr":
            uid = elem.get("uId")
            if uid is not None:
                packet_sources[uid] = (int(elem.get("fId", -1)), float(elem.get("fbTx", 0)))
                max_time = max(max_time, float(elem.get("fbTx", 0)))
        elif tag == "wpr":
            if max_packets is not None and len(packet_events) >= max_packets:
                elem.clear()
                continue
            uid = elem.get("uId")
            if uid not in packet_sources:
                elem.clear()
                continue
            from_id, _ = packet_sources[uid]
            to_id = int(elem.get("tId", -1))
            rx_time = float(elem.get("fbRx") or elem.get("lbRx") or 0)
            max_time = max(max_time, rx_time)
            if from_id >= 0 and to_id >= 0:
                packet_events.append((rx_time, from_id, to_id))
        elem.clear()

    positions: dict[int, list[tuple[float, float, float]]] = {nid: [] for nid in nodes}
    for event, elem in ET.iterparse(path, events=("end",)):
        if elem.tag == "node":
            nid = int(elem.get("id"))
            positions[nid].append((0.0, float(elem.get("locX")), float(elem.get("locY"))))
        elif elem.tag == "nu" and elem.get("p") == "p":
            nid = int(elem.get("id"))
            positions[nid].append((float(elem.get("t")), float(elem.get("x")), float(elem.get("y"))))
        elem.clear()

    for nid, track in positions.items():
        track.sort(key=lambda item: item[0])

    return nodes, positions, descriptions, packet_events, max_time


def node_at(positions: dict[int, list[tuple[float, float, float]]], nid: int, t: float):
    track = positions.get(nid, [])
    if not track:
        return 500.0, 500.0
    x, y = track[0][1], track[0][2]
    for ts, nx, ny in track:
        if ts <= t:
            x, y = nx, ny
        else:
            break
    return x, y


def active_packets(packet_events, t: float, window: float):
    start = t - window
    return [(f, to) for pt, f, to in packet_events if start <= pt <= t]


def render_video(
    anim_file: Path,
    output: Path,
    fps: int = 8,
    duration: float | None = None,
    packet_window: float = 0.4,
    max_packets: int = 8000,
):
    nodes, positions, descriptions, packet_events, max_time = parse_netanim(
        anim_file, max_packets=max_packets
    )
    if not nodes:
        raise SystemExit(f"No nodes found in {anim_file}")

    end_time = duration if duration is not None else max_time
    end_time = max(end_time, 1.0)
    frame_times = [
        i * end_time / max(int(end_time * fps), 1) for i in range(int(end_time * fps) + 1)
    ]

    fig, ax = plt.subplots(figsize=(10, 10))
    # Zoom on operational zone around command centre (500,500)
    ax.set_xlim(350, 650)
    ax.set_ylim(350, 650)
    ax.set_aspect("equal")
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.grid(True, alpha=0.25)
    # Operational zone ring
    op_circle = plt.Circle((500, 500), 120, fill=False, linestyle="--", color="#94a3b8", alpha=0.6)
    ax.add_patch(op_circle)
    ax.plot(500, 500, "+", color="green", markersize=12, markeredgewidth=2)
    title = ax.set_title(f"Network Animation — t=0.0s")

    scatter = ax.scatter([], [], s=[], c=[], edgecolors="black", linewidths=0.5, zorder=3)
    lines: list = []

    legend_handles = [
        mpatches.Patch(color="red", label="Command Center (Node 0)"),
        mpatches.Patch(color="blue", label="Field Units"),
        mpatches.Patch(color="black", label="Blackhole (Node 50)"),
        mpatches.Patch(color="orange", label="Packet transfer"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=8)

    def init():
        scatter.set_offsets(np.empty((0, 2)))
        return (scatter,)

    def update(frame_idx):
        nonlocal lines
        t = frame_times[min(frame_idx, len(frame_times) - 1)]
        title.set_text(f"Network Animation — t={t:.1f}s  ({anim_file.name})")

        for ln in lines:
            ln.remove()
        lines = []

        xs, ys, colors, sizes = [], [], [], []
        for nid, meta in sorted(nodes.items()):
            x, y = node_at(positions, nid, t)
            xs.append(x)
            ys.append(y)
            colors.append((meta["r"], meta["g"], meta["b"]))
            if nid == 0:
                sizes.append(180)
            elif nid == 50:
                sizes.append(120)
            else:
                sizes.append(35)

        scatter.set_offsets(list(zip(xs, ys)))
        scatter.set_color(colors)
        scatter.set_sizes(sizes)

        for from_id, to_id in active_packets(packet_events, t, packet_window):
            x1, y1 = node_at(positions, from_id, t)
            x2, y2 = node_at(positions, to_id, t)
            (ln,) = ax.plot([x1, x2], [y1, y2], color="orange", alpha=0.35, linewidth=0.8, zorder=1)
            lines.append(ln)

        return (scatter, *lines)

    animation = FuncAnimation(
        fig,
        update,
        init_func=init,
        frames=len(frame_times),
        interval=1000 / fps,
        blit=False,
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() == ".mp4" and shutil.which("ffmpeg"):
        writer = FFMpegWriter(fps=fps, bitrate=2500)
        animation.save(output, writer=writer, dpi=120)
    else:
        if output.suffix.lower() == ".mp4":
            output = output.with_suffix(".gif")
            print("[info] ffmpeg not found — saving GIF instead of MP4")
        animation.save(output, writer=PillowWriter(fps=fps), dpi=120)

    plt.close(fig)
    return output


def main():
    parser = argparse.ArgumentParser(description="Convert NetAnim XML to GIF/MP4 video")
    parser.add_argument("anim_file", type=Path, help="NetAnim XML file (e.g. results/aman-anim-aodv.xml)")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output video path")
    parser.add_argument("--fps", type=int, default=8, help="Frames per second")
    parser.add_argument("--duration", type=float, default=None, help="Max seconds to animate")
    parser.add_argument("--packet-window", type=float, default=0.4, help="Seconds of packet trails")
    args = parser.parse_args()

    if not args.anim_file.exists():
        print(f"File not found: {args.anim_file}")
        sys.exit(1)

    output = args.output or args.anim_file.with_suffix(".gif")
    saved = render_video(
        args.anim_file,
        output,
        fps=args.fps,
        duration=args.duration,
        packet_window=args.packet_window,
    )
    print(f"[Done] Video saved to: {saved}")


if __name__ == "__main__":
    main()
