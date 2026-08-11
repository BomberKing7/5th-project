#!/usr/bin/env python3
"""NetAnim file loader wrapper"""
import sys
import subprocess
from pathlib import Path

root = Path(__file__).parent
netanim_bin = root / "netanim" / "build" / "netanim"

if not netanim_bin.exists():
    print(f"NetAnim not found at {netanim_bin}")
    print("Run: ./setup_netanim.sh")
    sys.exit(1)

if len(sys.argv) < 2:
    print("Usage: ./open-anim.py <xml_file>")
    print("\nAvailable animations:")
    for f in sorted((root / "results").glob("*.xml")):
        print(f"  results/{f.name}")
    sys.exit(1)

xml_file = Path(sys.argv[1])
if not xml_file.is_absolute():
    xml_file = root / xml_file

if not xml_file.exists():
    print(f"Error: {xml_file} not found")
    sys.exit(1)

print(f"Opening: {xml_file}")
# Create a temporary script that will open the file
script = f'''
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

app = QApplication(sys.argv)

# Import after QApplication
import netanim

# Load the file
window = netanim.NetAnim()
window.openFile("{xml_file}")
window.show()

sys.exit(app.exec_())
'''

# Just run netanim directly - it should be able to accept file as argument
subprocess.run([str(netanim_bin), str(xml_file)])
