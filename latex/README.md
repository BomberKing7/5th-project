# LaTeX Defense Presentation (for Overleaf)

## Upload to Overleaf

Zip and upload this entire `latex/` folder:

```bash
cd /Users/ahmad/Documents/5th-project/latex
zip -r ../overleaf-defense.zip main.tex config.tex slides/ figures/
```

On Overleaf:
1. **New Project** → **Upload Project**
2. Set main file to **`main.tex`**
3. Compiler: **pdfLaTeX**
4. Click **Recompile** (twice for table of contents)

---

## What to edit (easy)

### 1. Your details — edit `config.tex` ONLY

```latex
\newcommand{\StudentName}{Ahmad}
\newcommand{\SupervisorName}{Dr. [Supervisor Name]}
\newcommand{\UniversityName}{[Your University Name]}
\newcommand{\DefenseDate}{August 2026}
```

### 2. Simulation numbers — edit `config.tex` after re-running

```latex
\newcommand{\AODVbPDR}{19.98}
\newcommand{\OLSRidsPDR}{17.06}
...
```

Or copy values from `../results/results_summary.md`.

### 3. Slide text — edit files in `slides/`

| File | Content |
|------|---------|
| `slides/02_intro.tex` | Motivation, problem, objectives |
| `slides/03_design.tex` | Topology, architecture |
| `slides/04_simulation.tex` | NS-3 parameters, scenarios |
| `slides/05_results.tex` | Results charts (uses figures/) |
| `slides/06_conclusion.tex` | Conclusion, thank you |

### 4. Charts — replace PNGs in `figures/`

After `./run_scenarios.sh`, copy new charts:

```bash
cp ../results/0*.png figures/
```

---

## File structure

```
latex/
├── main.tex          ← compile this (do not edit much)
├── config.tex        ← EDIT: name, numbers, university
├── slides/
│   ├── 01_title.tex
│   ├── 02_intro.tex
│   ├── 03_design.tex
│   ├── 04_simulation.tex
│   ├── 05_results.tex
│   └── 06_conclusion.tex
└── figures/          ← chart PNG files
```

---

## Slides included (~18 slides)

1. Title
2. Outline
3. Motivation
4. Problem Statement
5. Objectives
6. Blackhole Attack
7. Network Topology
8. Architecture
9. NS-3 Parameters
10. 9 Scenarios
11. Metrics
12. AODV Results (+ chart)
13. OLSR Results (+ chart)
14. Attack Impact (+ chart)
15. Routing Comparison (+ chart)
16. Security Overhead (+ chart)
17. Executive Dashboard (+ chart)
18. IDS Detection
19. Broadcast Stress Test
20. Conclusions
21. Future Work
22. Thank You

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Unicode error | Use `main.tex` + `config.tex` (ASCII-safe) |
| Image not found | Upload `figures/` folder with PNGs |
| Verbatim error | IDS slide uses `[fragile]` — do not remove it |
