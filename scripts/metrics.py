"""Shared FlowMonitor metrics parsing for Aman project scripts."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

SCENARIOS = {
    "aodv_base": ("aman-flow-aodv.xml", "AODV Baseline", "aodv"),
    "aodv_sec": ("aman-flow-aodv-secure.xml", "AODV + Security", "aodv"),
    "aodv_bh": ("aman-flow-aodv-blackhole.xml", "AODV + Blackhole", "aodv"),
    "aodv_ids": ("aman-flow-aodv-secure-blackhole.xml", "AODV + IDS", "aodv"),
    "olsr_base": ("aman-flow-olsr.xml", "OLSR Baseline", "olsr"),
    "olsr_sec": ("aman-flow-olsr-secure.xml", "OLSR + Security", "olsr"),
    "olsr_bh": ("aman-flow-olsr-blackhole.xml", "OLSR + Blackhole", "olsr"),
    "olsr_ids": ("aman-flow-olsr-secure-blackhole.xml", "OLSR + IDS", "olsr"),
    "broadcast": ("aman-flow-broadcast.xml", "Broadcast (100 units)", "broadcast"),
}


def parse_delay_ns(delay_str: str) -> float:
    s = delay_str.replace("+", "").strip()
    if s.endswith("ms"):
        return float(s[:-2]) * 1e6
    if s.endswith("ns"):
        return float(s[:-2])
    if s.endswith("s"):
        return float(s[:-1]) * 1e9
    return 0.0


def parse_delay_s(delay_str: str) -> float:
    return parse_delay_ns(delay_str) / 1e9


def analyze_file(xml_file: Path, sim_time: float = 300.0) -> dict | None:
    if not xml_file.exists():
        return None
    try:
        root = ET.parse(xml_file).getroot()
    except ET.ParseError:
        return None

    tx = rx = 0
    total_delay_ns = 0.0
    total_bytes = 0.0

    for flow in root.findall(".//Flow"):
        tx += int(flow.get("txPackets", 0))
        rx += int(flow.get("rxPackets", 0))
        total_delay_ns += parse_delay_ns(flow.get("delaySum", "0ns"))
        total_bytes += float(flow.get("rxBytes", 0))

    pdr = (rx / tx * 100.0) if tx else 0.0
    delay = (total_delay_ns / rx / 1e9) if rx else 0.0
    throughput = (total_bytes * 8.0 / sim_time / 1e3) if sim_time else 0.0

    return {
        "tx": tx,
        "rx": rx,
        "pdr": pdr,
        "delay": delay,
        "throughput": throughput,
        "loss_pct": 100.0 - pdr if tx else 0.0,
    }


def load_all(results_dir: Path, sim_time: float = 300.0, broadcast_time: float = 120.0) -> dict:
    out = {}
    for key, (fname, label, group) in SCENARIOS.items():
        t = broadcast_time if group == "broadcast" else sim_time
        m = analyze_file(results_dir / fname, sim_time=t)
        if m:
            out[key] = {**m, "label": label, "group": group, "file": fname}
    return out
