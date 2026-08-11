# شبكة أمان الطوارئ — Emergency Security MANET (NS-3)

NS-3 simulation of an emergency ad-hoc network with **AODV/OLSR**, **security overhead**, **blackhole attacks**, and **IDS detection**.

## Quick start

```bash
cd /Users/ahmad/Documents/5th-project

# 1. One-time: Python deps
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 2. NS-3 already installed in ./ns-3

# 3. Prepare everything for your presentation PDF
./prepare_presentation.sh
```

Output goes to **`presentation/`** — charts, GIFs, slide outline, results tables.

## Project structure

```
5th-project/
├── scratch/
│   ├── aman-emergency-network.cc    # Main sim (51 nodes, AODV/OLSR)
│   └── aman-emergency-broadcast.cc  # Stress test (100 units)
├── scripts/
│   ├── analyze_results.py           # Results table (Arabic)
│   ├── plot_results.py              # Bar charts
│   ├── netanim_to_video.py          # XML → GIF/MP4
│   └── export_presentation.py       # Bundle assets for PDF
├── results/                         # Raw XML + charts (generated)
├── presentation/                    # Ready for slides/PDF (generated)
│   ├── INDEX.txt
│   ├── assets/                      # Numbered charts & GIFs
│   └── docs/                        # Outline, scenarios, demo script
├── prepare_presentation.sh          # ⭐ Run this before presenting
├── run_scenarios.sh                 # All 9 scenarios + analysis
├── run_simulation.sh                # Single scenario
├── make_animation.sh                # Generate network GIF/MP4
├── setup_ns3.sh                     # Install NS-3 (already done)
└── setup_netanim.sh                 # Interactive animation viewer
```

## All 9 scenarios

| # | Name | Command flags | Output file |
|---|------|---------------|-------------|
| 1 | AODV baseline | `--routing=aodv` | `aman-flow-aodv.xml` |
| 2 | AODV + security | `--security=1` | `aman-flow-aodv-secure.xml` |
| 3 | AODV + blackhole | `--blackhole=1` | `aman-flow-aodv-blackhole.xml` |
| 4 | AODV + security + IDS | `--security=1 --blackhole=1` | `aman-flow-aodv-secure-blackhole.xml` |
| 5 | OLSR baseline | `--routing=olsr` | `aman-flow-olsr.xml` |
| 6 | OLSR + security | `--routing=olsr --security=1` | `aman-flow-olsr-secure.xml` |
| 7 | OLSR + blackhole | `--routing=olsr --blackhole=1` | `aman-flow-olsr-blackhole.xml` |
| 8 | OLSR + security + IDS | `--routing=olsr --security=1 --blackhole=1` | `aman-flow-olsr-secure-blackhole.xml` |
| 9 | Emergency broadcast | `broadcast --units=100` | `aman-flow-broadcast.xml` |

Run all: `./run_scenarios.sh`

## Scripts reference

| Script | Purpose |
|--------|---------|
| `./prepare_presentation.sh` | **Main** — builds presentation folder for PDF |
| `./run_scenarios.sh` | Run all 9 scenarios + charts + analysis |
| `./run_simulation.sh aodv` | Run one scenario |
| `./make_animation.sh` | Create network GIF (`BLACKHOLE=1` for attack) |
| `./setup_netanim.sh` | Install NetAnim GUI viewer |
| `./setup_ns3.sh` | Install NS-3 from scratch |

Environment variables: `SIM_TIME=300`, `QUICK=1`, `FULL=1`, `BLACKHOLE=1`, `ROUTING=olsr`

## Presentation PDF — what to insert

**LaTeX slides (Overleaf):** upload `overleaf-presentation.zip` → compile `latex/presentation.tex`

After `./prepare_presentation.sh`, use files from `presentation/assets/`:

1. `01_chart_aodv_comparison.png` — AODV results
2. `02_chart_olsr_comparison.png` — OLSR results
3. `03_chart_broadcast.png` — 100-unit stress test
4. `network_animation_01_baseline.gif` — normal network
5. `network_animation_02_blackhole.gif` — under attack
6. `network_animation_03_ids_active.gif` — IDS + security

Slide text & outline: `presentation/docs/presentation_outline.md`

## Live demo (5 minutes)

```bash
# Show one scenario running
./run_simulation.sh aodv --blackhole=1 --time=30

# Print results table
.venv/bin/python scripts/analyze_results.py --results-dir results --time 300

# Open animation
open presentation/assets/network_animation_02_blackhole.gif

# Or NetAnim (interactive)
./netanim/NetAnim results/aman-anim-aodv-blackhole.xml
```

## Network design

- **51 nodes**: command center (0), 49 field units (1–49), blackhole node (50)
- **WiFi 802.11b** ad-hoc, 1000×1000 m
- **Security**: AES-128 (16 B) + HMAC-SHA256 (32 B) packet overhead
- **IDS**: flags nodes with >80% drop ratio as blackhole
