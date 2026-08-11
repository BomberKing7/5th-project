# Quick Start: Presentation Setup & Compilation

## ⚡ TL;DR - Get Started in 5 Minutes

### Step 1: Install LaTeX (One-time setup)
```bash
# On macOS using Homebrew (easiest)
brew install --cask mactex-no-gui

# Takes 5-10 minutes depending on internet
```

### Step 2: Compile Presentation
```bash
cd /Users/ahmad/Documents/5th-project
pdflatex -interaction=nonstopmode presentation_project.tex
```

### Step 3: View PDF
```bash
open presentation_project.pdf
```

Done! 🎉 You now have a professional presentation.

---

## Installation Options

### Option A: MacTeX (Recommended for Mac)
```bash
brew install --cask mactex-no-gui
# Size: ~3.5 GB, but includes everything
# Time: 5-10 minutes
```

### Option B: BasicTeX (Lightweight)
```bash
brew install --cask basictex
# Size: ~90 MB
# Time: 1-2 minutes
# NOTE: May require: tlmgr install pgfplots pgf
```

### Option C: Use Online LaTeX (No Installation!)
If you prefer not to install:

1. Go to **Overleaf.com** (free account)
2. Create new project → Upload file
3. Upload `presentation_project.tex`
4. Compile automatically in browser
5. Download as PDF

**Note:** Recommended if computer is shared or limited space.

---

## Full Compilation Guide

### Basic Compilation
```bash
cd /Users/ahmad/Documents/5th-project
pdflatex presentation_project.tex
```

### Clean Compilation (Recommended)
```bash
# Removes old auxiliary files first
rm -f *.aux *.log *.nav *.out *.snm *.toc *.vrb

# Fresh compile
pdflatex -interaction=nonstopmode presentation_project.tex

# View result
open presentation_project.pdf
```

### Automated Script
Create file `compile_presentation.sh`:
```bash
#!/bin/bash
set -e

echo "🔄 Compiling presentation..."
cd /Users/ahmad/Documents/5th-project

# Clean old files
rm -f *.aux *.log *.nav *.out *.snm *.toc *.vrb presentation_project.pdf

# Compile
pdflatex -interaction=nonstopmode presentation_project.tex > /dev/null 2>&1

# View
echo "✓ Compilation complete!"
open presentation_project.pdf
echo "Opening PDF..."
```

Make executable and run:
```bash
chmod +x compile_presentation.sh
./compile_presentation.sh
```

---

## Editing the Presentation

### Using VS Code (Recommended)

1. **Install LaTeX Workshop extension:**
   - Open VS Code
   - Extensions (Cmd+Shift+X)
   - Search: "LaTeX Workshop"
   - Install by James Yu

2. **Configure auto-compile:**
   - Open Settings (Cmd+,)
   - Search: "latex-workshop.latex.autoBuild.run"
   - Set to "onFileChange"

3. **Edit and auto-compile:**
   - Open `presentation_project.tex` in VS Code
   - Make changes
   - Auto-compiles automatically
   - PDF updates in sync

### Using TextEdit (Built-in Mac)
```bash
# Open in TextEdit
open -a TextEdit presentation_project.tex
```
**Note:** Manual compilation needed after edits.

### Using Vim/Nano
```bash
# Edit in vim
vim presentation_project.tex

# Then manually compile
pdflatex presentation_project.tex
```

---

## Customizing with Your Data

### Quick Customization Checklist

- [ ] Update title (line 50)
- [ ] Update author name (line 53)
- [ ] Update date (line 54)
- [ ] Replace placeholder PDR values
- [ ] Replace placeholder delay values
- [ ] Replace placeholder throughput values
- [ ] Add your graphs/plots (optional)

### Where to Find Data

Run simulations first:
```bash
cd /Users/ahmad/Documents/5th-project

# Run all 9 scenarios
./full_workflow.sh

# This creates:
# - results/aman-anim-*.xml (animations)
# - results/aman-flow-*.xml (metrics)
# - results/simulation_analysis.png (graphs)
```

Extract metrics:
```bash
python3 scripts/analyze_results.py > metrics.txt
```

### Finding and Updating Values

**In presentation_project.tex, find:**

**Section 1: PDR Values** (around line 348)
```latex
Baseline (No threats) & 95\% & 97\% & - & - \\
```
Replace `95` and `97` with your actual numbers.

**Section 2: Delay Values** (around line 367)
```latex
Baseline & 120 & 85 & OLSR faster \\
```
Replace `120` and `85` with your numbers.

**Section 3: Graphs** (around line 390)
```latex
% Either:
% 1. Keep the tikzpicture code, or
% 2. Replace with: \includegraphics[width=0.8\textwidth]{results/simulation_analysis.png}
```

---

## Presentation Features

### Built-in Slides (Count: 25 slides)

1. **Title Slide** - Project name and authors
2. **Outline** - Table of contents
3. **Project Overview** - What and why
4. **Project Goals** - Objectives and challenges
5. **Network Topology** - 51 nodes, architecture
6. **AODV Protocol** - How it works
7. **OLSR Protocol** - How it works
8. **Protocol Comparison** - AODV vs OLSR
9. **Security Mechanisms** - AES-128 + HMAC-SHA256
10. **IDS Detection** - Blackhole detection
11. **9 Scenarios** - Test matrix
12. **Simulation Parameters** - Configuration
13. **PDR Results** - Packet delivery
14. **Delay Results** - End-to-end latency
15. **Throughput** - Network throughput (with chart)
16. **Attack Detection** - IDS accuracy
17. **Security Impact** - Overhead analysis
18. **NetAnim Visualization** - Animation tool
19. **Animation Features** - Interactivity
20. **Comparative Analysis** - AODV vs OLSR detailed
21. **Threat Impact** - Performance degradation
22. **Methodology** - How we tested
23. **Validation** - Verification approach
24. **Key Findings** - Main results
25. **Future Work** - Extensions
26. **Quick Start** - How to run
27. **Understanding Results** - Output explanation
28. **Summary** - Thank you slide

**Total presentation time:** 15-20 minutes

---

## Presentation Flow for Audience

### For Beginners (No background):

**5-minute version:**
- Slide 1-2: What is this?
- Slide 3-4: Why does it matter?
- Slide 13-15: Here's what we found
- Slide 27: Questions?

**10-minute version:**
- Slide 1-2: Introduction
- Slide 3-5: Problem statement
- Slide 8: Routing protocols explained
- Slide 13-18: Results and findings
- Slide 27: Q&A

**20-minute version:**
- All slides in order!

### For Technical Audience:

Start at slide 6 (skip overview), focus on:
- Routing protocol details
- IDS algorithm
- Performance metrics
- Attack detection accuracy

---

## Troubleshooting

### Error: "pdflatex: command not found"
```bash
# Install LaTeX
brew install --cask mactex-no-gui
# Or use Overleaf instead
```

### Error: "! Undefined control sequence"
- Check for typos in LaTeX commands
- Verify all packages are spelled correctly
- Look at line number in error message

### Error: "! Missing \$ inserted"
- Math mode issue
- Check lines with `$` or `$$`
- May need to escape special characters

### PDF opens but looks wrong
- Try recompiling
- Clear cache: `rm -f *.aux *.log *.out`
- Recompile fresh

### Compilation too slow
- Normal for first compile (5-30 seconds)
- Subsequent compiles faster
- Use `pdflatex` (not `xelatex` which is slower)

---

## Sharing Your Presentation

### Export as PDF
```bash
# Already created as: presentation_project.pdf
# Ready to email or upload
```

### Export for Web
```bash
# Convert PDF to images
pdfimages -png presentation_project.pdf slide
# Creates: slide-001.png, slide-002.png, etc.
```

### Export for Printing
```bash
# Handout version (4 slides per page)
pdflatex -interaction=nonstopmode "\newcommand\handout{1}\input{presentation_project}"
# Creates presentation_project.pdf with condensed layout
```

### Make Handout Script
```bash
#!/bin/bash
# Create handout version
pdflatex -interaction=nonstopmode presentation_project.tex
pdftops -paper A4 presentation_project.pdf presentation_handout.ps
pstopdf presentation_handout.ps -o presentation_handout.pdf
rm presentation_handout.ps
```

---

## Pro Tips for Presenting

### Before the Presentation
- ✓ Test on the actual projector/screen
- ✓ Check PDF reader works smoothly
- ✓ Practice transitions and timing
- ✓ Have laptop charged and ready
- ✓ Disable notifications (Do Not Disturb)

### During the Presentation
- ✓ Use fullscreen mode (F5 in PDF reader)
- ✓ Advance with keyboard arrows
- ✓ Use presenter notes (print separate)
- ✓ Keep audience engaged with questions
- ✓ Be ready to answer about simulations

### After the Presentation
- ✓ Save presentation as read-only copy
- ✓ Email PDF to attendees
- ✓ Keep original editable file for future use

---

## File Organization

```
/Users/ahmad/Documents/5th-project/
├── presentation_project.tex          ← ⭐ MAIN FILE (edit this)
├── presentation_project.pdf          ← Generated PDF (view this)
├── PRESENTATION_GUIDE.md             ← Detailed customization guide
├── QUICK_START.md                    ← This file
├── compile_presentation.sh           ← Auto-compile script (optional)
├── SCENARIO_COMMANDS.txt             ← How to run simulations
├── EVENT_LOGGING_GUIDE.md            ← Terminal output guide
├── results/
│   ├── simulation_analysis.png       ← Graphs (add to presentation)
│   ├── aman-anim-*.xml
│   └── aman-flow-*.xml
└── scripts/
    ├── analyze_results.py
    ├── plot_results.py
    └── ...
```

---

## Next Steps

1. **Install LaTeX** (if not already done)
   ```bash
   brew install --cask mactex-no-gui
   ```

2. **Compile the presentation**
   ```bash
   cd /Users/ahmad/Documents/5th-project
   pdflatex presentation_project.tex
   ```

3. **Customize with your data**
   - Run simulations
   - Extract metrics
   - Update tables and graphs

4. **Practice presenting**
   - Read through slides
   - Time your presentation
   - Prepare for questions

5. **Share with audience**
   - Export as PDF
   - Create handouts
   - Send via email

---

## Support & Resources

### LaTeX Help
- **Overleaf Tutorials:** https://www.overleaf.com/learn
- **Beamer Manual:** https://ctan.org/pkg/beamer
- **TikZ/PGF Plots:** https://www.ctan.org/pkg/pgfplots

### Presentation Help
- **VS Code LaTeX Workshop:** https://github.com/James-Yu/LaTeX-Workshop
- **MacTeX Installation:** http://www.tug.org/mactex/

### Project Help
- See PRESENTATION_GUIDE.md for detailed instructions
- See SCENARIO_COMMANDS.txt for running simulations
- See EVENT_LOGGING_GUIDE.md for understanding output

---

**You're all set!** 🚀 Create an amazing presentation! 📊
