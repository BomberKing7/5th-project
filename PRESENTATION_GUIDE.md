# LaTeX Presentation Guide

## File Overview

- **presentation_project.tex** - Main presentation file (editable LaTeX)
- This guide explains how to compile, customize, and present

## Prerequisites

### On macOS, install LaTeX:

```bash
# Using Homebrew (easiest)
brew install --cask mactex-no-gui

# Or full MacTeX (includes GUI tools)
brew install --cask mactex
```

### Verify installation:
```bash
pdflatex --version
```

## Compiling the Presentation

### Option 1: From Command Line

```bash
cd /Users/ahmad/Documents/5th-project

# Compile to PDF
pdflatex -interaction=nonstopmode presentation_project.tex

# Clean up auxiliary files
rm -f *.aux *.log *.nav *.out *.snm *.toc *.vrb
```

### Option 2: Using VS Code (Recommended)

1. **Install LaTeX Workshop extension**
   - Open VS Code
   - Extensions → Search "LaTeX Workshop"
   - Install by James Yu

2. **Compile directly**
   - Open `presentation_project.tex`
   - Click "TEX" in bottom toolbar
   - Select "Build LaTeX project"
   - Output PDF opens automatically

3. **Auto-compile on save**
   - Enable in VS Code settings: `latex-workshop.latex.autoBuild.run`

## Output File

After compilation:
- **presentation_project.pdf** - Your presentation slides

## How to Customize with Real Data

### 1. **Add Actual Performance Data**

Find these sections and replace placeholder values:

**Line ~350 (Packet Delivery Ratio Table):**
```latex
\begin{tabular}{|l|c|c|c|c|}
\hline
\textbf{Scenario} & \textbf{AODV} & \textbf{OLSR} & \textbf{Security Impact} & \textbf{Blackhole Impact} \\
\hline
Baseline (No threats) & 95\% & 97\% & - & - \\  % <- REPLACE THESE NUMBERS
With Security & 94\% & 96\% & -1\% & - \\
With Blackhole & 45\% & 52\% & - & -50\% \\
Security + Blackhole & 44\% & 51\% & -1\% & -51\% \\
\hline
\end{tabular}
```

To get your actual numbers:
```bash
cd /Users/ahmad/Documents/5th-project
python3 scripts/analyze_results.py
```

### 2. **Add Graphs from Your Simulations**

Generate graphs:
```bash
python3 scripts/plot_results.py
```

Add graphs to presentation (replace placeholder chart):

**Find section "Throughput" (around line 370):**
```latex
\begin{frame}
\frametitle{Network Throughput}

% Replace the tikzpicture block with your actual graph:
\includegraphics[width=0.9\textwidth]{simulation_analysis.png}

\textbf{Observations:}
\begin{itemize}
    \item OLSR maintains higher throughput
    \item Security overhead minimal
    \item Blackhole causes significant reduction
\end{itemize}
\end{frame}
```

### 3. **Update Project-Specific Details**

Search and replace in LaTeX file:

- **Line 50 (Title):** Change to your project name
- **Line 51 (Subtitle):** Update with your specific focus
- **Line 53 (Author):** Your name/team
- **Line 54 (Date):** Presentation date
- **Line 55 (Institute):** Your institution

```latex
\title[Your Project Name]{\textbf{Your Full Project Title}}
\subtitle{Your specific research questions}
\author{Your Name / Team Name}
\date{August 11, 2026}  % <- Update this
\institute{Your University / Organization}
```

### 4. **Add Simulation Results Table**

Replace placeholder table values with your actual results:

```bash
# Run all scenarios
./full_workflow.sh

# Extract results
grep "PDR\|Delay\|Throughput" aman-flow-*.xml
```

## Presentation Tips

### Before Presenting

1. **Compile and check PDF:**
   ```bash
   pdflatex presentation_project.tex
   open presentation_project.pdf
   ```

2. **Test animations** (if embedded)
   - PDF reader should support transitions
   - Recommended: Adobe Reader or Preview on Mac

3. **Print backup slides** (optional)
   - Some slides have detailed technical content

### During Presentation

**Opening (1-2 min):**
- Show title slide
- Quick outline of what you'll cover
- Why this matters (emergency communications)

**Sections (10-15 min total):**

1. **Project Overview** (2 min)
   - What is the project about?
   - Why is it important?
   - Audience: No technical background assumed

2. **Network Architecture** (2 min)
   - Show the topology diagram
   - Explain node types (command center, field units, blackhole)
   - Physical parameters

3. **Routing Protocols** (2 min)
   - Quick comparison: AODV vs OLSR
   - Key differences (on-demand vs proactive)
   - Which is better? (with data)

4. **Security & Attacks** (2 min)
   - What is a blackhole attack?
   - How does IDS detect it?
   - Show detection metrics

5. **Results** (3-4 min)
   - Show performance graphs
   - Highlight key findings
   - Discuss implications

6. **Conclusions** (1 min)
   - Summary of main points
   - Recommendations
   - Future work

**Q&A** (5-10 min)
- Be prepared to explain:
  - Why OLSR is better
  - How blackhole detection works
  - Security overhead trade-offs

### Slide Navigation in PDF

- **Next slide:** Right arrow or spacebar
- **Previous slide:** Left arrow or backspace
- **Fullscreen:** F5 (press ESC to exit)
- **Laser pointer:** L (in some PDF readers)
- **Zoom:** +/- or pinch gesture

## Customization Examples

### Example 1: Replace a Data Table

**Before:**
```latex
\begin{tabular}{|l|c|c|c|}
\hline
\textbf{Scenario} & \textbf{PDR} & \textbf{Delay} & \textbf{Throughput} \\
\hline
AODV & 95\% & 120ms & 920kbps \\
OLSR & 97\% & 85ms & 945kbps \\
\hline
\end{tabular}
```

**After (with your data):**
```latex
\begin{tabular}{|l|c|c|c|}
\hline
\textbf{Scenario} & \textbf{PDR} & \textbf{Delay} & \textbf{Throughput} \\
\hline
AODV & 94.2\% & 118ms & 918kbps \\      % Your actual data
OLSR & 96.8\% & 82ms & 943kbps \\       % Your actual data
\hline
\end{tabular}
```

### Example 2: Add a New Slide

```latex
% Add after any existing frame:
\begin{frame}
\frametitle{Your New Slide Title}
\textbf{Key Points:}
\begin{itemize}
    \item First point
    \item Second point
    \item Third point
\end{itemize}

\vspace{0.5cm}
\textbf{Details:}
Your explanation here...
\end{frame}
```

### Example 3: Insert an Image

```latex
\begin{frame}
\frametitle{Network Topology}

\begin{center}
\includegraphics[width=0.8\textwidth]{path/to/your/image.png}
\end{center}

\textbf{Caption:} Your description
\end{frame}
```

## Debugging LaTeX Errors

If you get compilation errors:

1. **Check the log:**
   ```bash
   less presentation_project.log
   ```

2. **Common issues:**
   - Unmatched braces: `{` or `}`
   - Backslash before special characters
   - Undefined commands or packages

3. **Quick fix:**
   - Remove problematic line
   - Run `pdflatex` again
   - Incrementally add back content

## Directory Structure

```
5th-project/
├── presentation_project.tex      ← Main presentation (edit this)
├── presentation_project.pdf      ← Output (auto-generated)
├── SCENARIO_COMMANDS.txt         ← Reference for running sims
├── EVENT_LOGGING_GUIDE.md        ← Logging details
├── results/                      ← Simulation outputs
│   ├── aman-anim-*.xml
│   ├── aman-flow-*.xml
│   └── simulation_analysis.png   ← Graphs (add to slides)
└── scripts/
    ├── analyze_results.py        ← Extract metrics
    └── plot_results.py           ← Generate graphs
```

## Creating PDF Handouts

For a printer-friendly version:

1. **Modify document class** (line 3):
```latex
% Before:
\documentclass[11pt, aspectratio=16:9]{beamer}

% After (for handouts):
\documentclass[11pt, aspectratio=16:9, handout]{beamer}
```

2. **Recompile:**
```bash
pdflatex presentation_project.tex
```

3. **Result:** Multiple slides per page (suitable for printing)

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `→` | Next slide |
| `←` | Previous slide |
| `Space` | Next slide |
| `Backspace` | Previous slide |
| `F5` | Fullscreen (presentation mode) |
| `ESC` | Exit fullscreen |
| `G` | Go to slide number |
| `B` | Black screen |
| `W` | White screen |

## Exporting Handouts

To create a handout version (4 slides per page):

```bash
pdflatex -jobname=presentation_handout "\def\handout{1}\input{presentation_project.tex}"
```

Then modify the document class to include `handout` option.

## Tips for Great Presentation

### Content
- ✓ Keep it simple (1 idea per slide)
- ✓ Use visuals when possible
- ✓ Avoid reading directly from slides
- ✓ Tell a story (problem → solution → results)

### Delivery
- ✓ Practice timing (aim for 15-20 min)
- ✓ Speak clearly and loudly
- ✓ Make eye contact with audience
- ✓ Use pointer/laser to highlight details

### Design
- ✓ Keep font sizes readable (24pt minimum for body)
- ✓ Use consistent colors
- ✓ Avoid cluttered slides
- ✓ One graph/table per slide

## Getting Help

### LaTeX Documentation
- Overleaf: https://www.overleaf.com/learn
- Beamer Guide: https://ctan.org/pkg/beamer
- TikZ Manual: https://ctan.org/pkg/pgf

### Common Issues
- Missing package? `sudo tlmgr install packagename`
- Compile error? Check matching braces `{}`
- PDF won't render? Recompile with `--interaction=nonstopmode`

---

**Ready to present!** Good luck! 🎉
